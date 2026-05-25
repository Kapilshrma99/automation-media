"""
YouTube Upload Routes
"""
import logging
from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Video, VideoStatus
from app.schemas import YouTubeUploadRequest
from app.workers.tasks import upload_to_youtube_task

router = APIRouter(prefix="/api/youtube", tags=["youtube"])
logger = logging.getLogger(__name__)


@router.post("/upload/{video_id}")
async def upload_to_youtube(
    video_id: int,
    request: YouTubeUploadRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Upload an approved video to YouTube
    Requires video to be in APPROVED status
    """
    try:
        video = db.query(Video).filter(Video.id == video_id).first()
        
        if not video:
            raise HTTPException(status_code=404, detail="Video not found")
        
        # Check if video is approved
        if video.status != VideoStatus.APPROVED:
            raise HTTPException(
                status_code=400,
                detail=f"Video must be approved first. Current status: {video.status}"
            )
        
        # Start background upload task
        background_tasks.add_task(
            upload_to_youtube_task,
            video_id,
            request.title,
            request.description,
            request.tags
        )
        
        logger.info(f"YouTube upload started for video: {video_id}")
        
        return {
            "status": "upload_started",
            "video_id": video_id,
            "message": "Video upload to YouTube has started in the background"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error starting YouTube upload: {e}")
        raise HTTPException(status_code=500, detail=str(e))
