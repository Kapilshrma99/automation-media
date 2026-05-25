"""
Celery tasks for background video generation
"""
import logging
import os
from datetime import datetime
from celery import shared_task
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import DATABASE_URL, GENERATED_DIR
from app.models import Video, VideoVersion, VideoStatus
from app.services.ai_service import AIService
from app.services.tts_service import TTSService
from app.services.subtitle_service import SubtitleService
from app.services.video_service import VideoService
from app.services.telegram_service import TelegramService
from app.config import GOOGLE_API_KEY, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

logger = logging.getLogger(__name__)

# Setup database connection for tasks
if "sqlite" in DATABASE_URL:
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(DATABASE_URL)

TaskSession = sessionmaker(bind=engine)


@shared_task(bind=True, max_retries=3)
def generate_video_task(self, video_id: int):
    """
    Generate video in background
    """
    session = TaskSession()
    
    try:
        video = session.query(Video).filter(Video.id == video_id).first()
        
        if not video:
            logger.error(f"Video not found: {video_id}")
            return {"status": "error", "message": "Video not found"}
        
        logger.info(f"Starting video generation: {video_id}")
        
        # Create timestamp-based directory for this video
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        video_dir = os.path.join(GENERATED_DIR, f"video_{video_id}_{timestamp}")
        os.makedirs(video_dir, exist_ok=True)
        
        # Step 1: Generate script
        logger.info(f"Generating script for video {video_id}")
        ai_service = AIService(GOOGLE_API_KEY)
        script = ai_service.generate_script(video.topic, video.tone, video.duration)
        
        # Step 2: Generate voiceover
        logger.info(f"Generating voiceover for video {video_id}")
        tts_service = TTSService(api_key="")  # Using dummy for MVP
        audio_path = os.path.join(video_dir, "voiceover.wav")
        audio_path = tts_service.generate_voiceover(script, audio_path)
        
        # Step 3: Generate subtitles
        logger.info(f"Generating subtitles for video {video_id}")
        subtitle_path = os.path.join(video_dir, "subtitles.srt")
        SubtitleService.generate_subtitles(script, video.duration, subtitle_path)
        
        # Step 4: Generate video
        logger.info(f"Generating video for video {video_id}")
        video_path = os.path.join(video_dir, "video.mp4")
        video_path = VideoService.generate_video(
            script, audio_path, subtitle_path, video_path, video.duration, video.topic
        )

        if not os.path.exists(video_path) or os.path.getsize(video_path) == 0:
            raise RuntimeError(f"Video generation produced no usable file: {video_path}")
        
        # Step 5: Save to database
        video.script = script
        video.voice_file_path = audio_path
        video.subtitle_file_path = subtitle_path
        video.video_file_path = video_path
        video.status = VideoStatus.GENERATED
        video.updated_at = datetime.utcnow()
        session.commit()
        
        # Step 6: Create video version
        version = VideoVersion(
            video_id=video_id,
            script=script,
            voice_file_path=audio_path,
            subtitle_file_path=subtitle_path,
            video_file_path=video_path,
            version_number=video.current_version
        )
        session.add(version)
        session.commit()
        
        # Step 7: Send to Telegram
        logger.info(f"Sending video to Telegram: {video_id}")
        telegram_service = TelegramService(TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID)
        sent = telegram_service.send_video_for_approval(
            video_path, video_id, video.topic, script, video.current_version
        )
        
        if sent:
            video.status = VideoStatus.SENT_TO_TELEGRAM
            session.commit()
            logger.info(f"Video sent to Telegram for approval: {video_id}")
        else:
            logger.warning(f"Video generated but not sent to Telegram: {video_id}")
        
        logger.info(f"Video generation completed: {video_id}")
        return {
            "status": "success",
            "video_id": video_id,
            "message": "Video generated and sent to Telegram"
        }
    
    except Exception as e:
        logger.error(f"Error generating video {video_id}: {e}")
        
        # Update video status to failed
        try:
            video = session.query(Video).filter(Video.id == video_id).first()
            if video:
                video.status = VideoStatus.FAILED
                video.error_message = str(e)
                video.updated_at = datetime.utcnow()
                session.commit()
        except Exception as db_error:
            logger.error(f"Error updating video status: {db_error}")
        
        # Retry with exponential backoff
        raise self.retry(exc=e, countdown=60 * (2 ** self.request.retries))
    
    finally:
        session.close()


@shared_task
def upload_to_youtube_task(video_id: int, title: str, description: str, tags: list = None):
    """
    Upload approved video to YouTube
    """
    session = TaskSession()
    
    try:
        from app.services.youtube_service import YouTubeService
        
        video = session.query(Video).filter(Video.id == video_id).first()
        
        if not video or video.status != VideoStatus.APPROVED:
            logger.warning(f"Video not in approved status: {video_id}")
            return {"status": "error", "message": "Video not approved"}
        
        if not os.path.exists(video.video_file_path):
            raise FileNotFoundError(f"Video file not found: {video.video_file_path}")
        
        logger.info(f"Uploading video to YouTube: {video_id}")
        
        youtube_service = YouTubeService()
        result = youtube_service.upload_video(
            video.video_file_path,
            title,
            description,
            tags
        )
        
        if result["success"]:
            video.youtube_video_id = result["video_id"]
            video.youtube_url = result["url"]
            video.status = VideoStatus.UPLOADED
            video.updated_at = datetime.utcnow()
            session.commit()
            
            logger.info(f"Video uploaded to YouTube: {result['url']}")
            return {
                "status": "success",
                "video_id": video_id,
                "youtube_url": result["url"]
            }
        else:
            raise Exception(result.get("error", "Unknown upload error"))
    
    except Exception as e:
        logger.error(f"Error uploading video to YouTube: {e}")
        
        try:
            video = session.query(Video).filter(Video.id == video_id).first()
            if video:
                video.status = VideoStatus.FAILED
                video.error_message = str(e)
                video.updated_at = datetime.utcnow()
                session.commit()
        except Exception as db_error:
            logger.error(f"Error updating video status: {db_error}")
        
        return {"status": "error", "message": str(e)}
    
    finally:
        session.close()
