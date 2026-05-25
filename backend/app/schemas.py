from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.models import VideoStatus


class VideoVersionSchema(BaseModel):
    id: int
    video_id: int
    script: str
    version_number: int
    created_at: datetime

    class Config:
        from_attributes = True


class VideoBase(BaseModel):
    topic: str
    tone: str = "motivational"
    duration: int = 30


class VideoCreate(VideoBase):
    pass


class VideoUpdate(BaseModel):
    topic: Optional[str] = None
    tone: Optional[str] = None
    duration: Optional[int] = None


class VideoResponse(VideoBase):
    id: int
    script: Optional[str] = None
    voice_file_path: Optional[str] = None
    subtitle_file_path: Optional[str] = None
    video_file_path: Optional[str] = None
    status: VideoStatus
    youtube_video_id: Optional[str] = None
    youtube_url: Optional[str] = None
    error_message: Optional[str] = None
    current_version: int
    created_at: datetime
    updated_at: datetime
    versions: List[VideoVersionSchema] = []

    class Config:
        from_attributes = True


class VideoListResponse(BaseModel):
    total: int
    pending: int
    approved: int
    uploaded: int
    failed: int
    videos: List[VideoResponse]


class ApproveVideoRequest(BaseModel):
    version_number: Optional[int] = None


class RejectVideoRequest(BaseModel):
    reason: Optional[str] = None


class RegenerateVideoRequest(BaseModel):
    tone: Optional[str] = None
    duration: Optional[int] = None


class YouTubeUploadRequest(BaseModel):
    title: str
    description: str
    tags: Optional[List[str]] = None
    made_for_kids: bool = False
    schedule_time: Optional[datetime] = None


class TelegramWebhookRequest(BaseModel):
    update_id: int
    message: Optional[dict] = None
    callback_query: Optional[dict] = None


class VideoGenerationResponse(BaseModel):
    id: int
    status: VideoStatus
    message: str
    task_id: Optional[str] = None
