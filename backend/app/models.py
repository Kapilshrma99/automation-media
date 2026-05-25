from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base


class VideoStatus(str, enum.Enum):
    PENDING = "pending"
    GENERATED = "generated"
    SENT_TO_TELEGRAM = "sent_to_telegram"
    APPROVED = "approved"
    REJECTED = "rejected"
    UPLOADED = "uploaded"
    FAILED = "failed"


class Video(Base):
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String(255), index=True)
    tone = Column(String(50), default="motivational")
    duration = Column(Integer, default=30)
    script = Column(Text, nullable=True)
    voice_file_path = Column(String(500), nullable=True)
    subtitle_file_path = Column(String(500), nullable=True)
    video_file_path = Column(String(500), nullable=True)
    status = Column(Enum(VideoStatus), default=VideoStatus.PENDING, index=True)
    youtube_video_id = Column(String(255), nullable=True)
    youtube_url = Column(String(500), nullable=True)
    error_message = Column(Text, nullable=True)
    current_version = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    versions = relationship("VideoVersion", back_populates="video", cascade="all, delete-orphan")


class VideoVersion(Base):
    __tablename__ = "video_versions"

    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"), index=True)
    script = Column(Text)
    voice_file_path = Column(String(500), nullable=True)
    subtitle_file_path = Column(String(500), nullable=True)
    video_file_path = Column(String(500))
    version_number = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    video = relationship("Video", back_populates="versions")
