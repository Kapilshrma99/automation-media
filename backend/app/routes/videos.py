"""
Videos API Routes
"""
import logging
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import func, case, Integer

from app.database import get_db
from app.models import Video, VideoVersion, VideoStatus
from app.schemas import (
    VideoCreate, VideoResponse, VideoListResponse, ApproveVideoRequest,
    RejectVideoRequest, RegenerateVideoRequest, VideoGenerationResponse
)
from app.workers.tasks import generate_video_task, upload_to_youtube_task

router = APIRouter(prefix="/api/videos", tags=["videos"])
logger = logging.getLogger(__name__)


@router.post("/generate", response_model=VideoGenerationResponse)
async def generate_video(
    video_data: VideoCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Generate a new video
    Starts background task for video generation
    """
    try:
        # Create video record
        video = Video(
            topic=video_data.topic,
            tone=video_data.tone,
            duration=video_data.duration,
            status=VideoStatus.PENDING
        )
        db.add(video)
        db.commit()
        db.refresh(video)
        
        # Add background task
        background_tasks.add_task(generate_video_task, video.id)
        
        logger.info(f"Video generation started: {video.id}")
        
        return VideoGenerationResponse(
            id=video.id,
            status=video.status,
            message="Video generation started",
            task_id=str(video.id)
        )
    
    except Exception as e:
        logger.error(f"Error creating video: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("", response_model=VideoListResponse)
async def list_videos(
    skip: int = 0,
    limit: int = 20,
    status: str = None,
    db: Session = Depends(get_db)
):
    """
    List all videos with optional filtering
    """
    try:
        query = db.query(Video).order_by(Video.created_at.desc())
        
        if status:
            try:
                status_enum = VideoStatus(status)
                query = query.filter(Video.status == status_enum)
            except ValueError:
                raise HTTPException(status_code=400, detail=f"Invalid status: {status}")
        
        total = query.count()
        videos = query.offset(skip).limit(limit).all()
        
        # Get statistics
        stats = db.query(
            func.count(Video.id).label("total"),
            func.sum(case((Video.status == VideoStatus.PENDING, 1), else_=0)).cast(Integer).label("pending"),
            func.sum(case((Video.status == VideoStatus.APPROVED, 1), else_=0)).cast(Integer).label("approved"),
            func.sum(case((Video.status == VideoStatus.UPLOADED, 1), else_=0)).cast(Integer).label("uploaded"),
            func.sum(case((Video.status == VideoStatus.FAILED, 1), else_=0)).cast(Integer).label("failed"),
        ).first()
        
        return VideoListResponse(
            total=total,
            pending=stats.pending or 0,
            approved=stats.approved or 0,
            uploaded=stats.uploaded or 0,
            failed=stats.failed or 0,
            videos=[VideoResponse.model_validate(v) for v in videos]
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error listing videos: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{video_id}", response_model=VideoResponse)
async def get_video(video_id: int, db: Session = Depends(get_db)):
    """
    Get specific video details
    """
    try:
        video = db.query(Video).filter(Video.id == video_id).first()
        
        if not video:
            raise HTTPException(status_code=404, detail="Video not found")
        
        return VideoResponse.model_validate(video)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting video: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{video_id}/approve", response_model=VideoResponse)
async def approve_video(
    video_id: int,
    request: ApproveVideoRequest,
    db: Session = Depends(get_db)
):
    """
    Approve a video for YouTube upload
    """
    try:
        video = db.query(Video).filter(Video.id == video_id).first()
        
        if not video:
            raise HTTPException(status_code=404, detail="Video not found")
        
        if video.status not in [VideoStatus.GENERATED, VideoStatus.SENT_TO_TELEGRAM, VideoStatus.REJECTED]:
            raise HTTPException(
                status_code=400,
                detail=f"Cannot approve video with status: {video.status}"
            )
        
        video.status = VideoStatus.APPROVED
        video.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(video)
        
        logger.info(f"Video approved: {video_id}")
        
        return VideoResponse.model_validate(video)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error approving video: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{video_id}/reject", response_model=VideoResponse)
async def reject_video(
    video_id: int,
    request: RejectVideoRequest,
    db: Session = Depends(get_db)
):
    """
    Reject a video
    """
    try:
        video = db.query(Video).filter(Video.id == video_id).first()
        
        if not video:
            raise HTTPException(status_code=404, detail="Video not found")
        
        video.status = VideoStatus.REJECTED
        video.error_message = request.reason or "Rejected by user"
        video.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(video)
        
        logger.info(f"Video rejected: {video_id}")
        
        return VideoResponse.model_validate(video)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error rejecting video: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{video_id}/regenerate", response_model=VideoGenerationResponse)
async def regenerate_video(
    video_id: int,
    request: RegenerateVideoRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Regenerate a video with new settings
    """
    try:
        video = db.query(Video).filter(Video.id == video_id).first()
        
        if not video:
            raise HTTPException(status_code=404, detail="Video not found")
        
        # Update video settings if provided
        if request.tone:
            video.tone = request.tone
        if request.duration:
            video.duration = request.duration
        
        # Increment version
        video.current_version += 1
        video.status = VideoStatus.PENDING
        video.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(video)
        
        # Start background task
        background_tasks.add_task(generate_video_task, video.id)
        
        logger.info(f"Video regeneration started: {video_id} (version {video.current_version})")
        
        return VideoGenerationResponse(
            id=video.id,
            status=video.status,
            message=f"Video regeneration started (version {video.current_version})",
            task_id=str(video.id)
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error regenerating video: {e}")
        raise HTTPException(status_code=500, detail=str(e))
