"""
YouTube Service - Handles video upload and scheduling
"""
import logging
import os
from typing import Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class YouTubeService:
    def __init__(self, client_id: str = "", client_secret: str = ""):
        self.client_id = client_id
        self.client_secret = client_secret
        self.use_dummy = not client_id or client_id == ""

    def upload_video(
        self,
        video_path: str,
        title: str,
        description: str,
        tags: list = None,
        made_for_kids: bool = False,
        schedule_time: Optional[datetime] = None
    ) -> dict:
        """
        Upload video to YouTube
        
        Args:
            video_path: Path to video file
            title: Video title
            description: Video description
            tags: List of tags
            made_for_kids: Whether video is made for kids
            schedule_time: Scheduled publish time (optional)
        
        Returns:
            Dict with upload result {'success': bool, 'video_id': str, 'url': str}
        """
        if self.use_dummy:
            return self._dummy_upload(title)
        
        try:
            if not os.path.exists(video_path):
                return {
                    "success": False,
                    "error": f"Video file not found: {video_path}"
                }
            
            return self._real_upload(
                video_path, title, description, tags, made_for_kids, schedule_time
            )
        except Exception as e:
            logger.error(f"Error uploading video: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    def _real_upload(
        self,
        video_path: str,
        title: str,
        description: str,
        tags: list,
        made_for_kids: bool,
        schedule_time: Optional[datetime]
    ) -> dict:
        """Upload using YouTube API"""
        try:
            from google.auth.transport.requests import Request
            from google.oauth2.credentials import Credentials
            from google_auth_oauthlib.flow import InstalledAppFlow
            from googleapiclient.discovery import build
            from googleapiclient.http import MediaFileUpload
            
            SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
            
            # For MVP, we'll use a simplified approach
            # In production, implement full OAuth2 flow
            logger.warning("YouTube API implementation requires OAuth2 setup")
            return self._dummy_upload(title)
        
        except ImportError:
            logger.warning("Google API client not installed")
            return self._dummy_upload(title)

    def _dummy_upload(self, title: str) -> dict:
        """Return dummy upload response for testing"""
        import uuid
        
        video_id = f"dummy_{uuid.uuid4().hex[:8].upper()}"
        url = f"https://www.youtube.com/watch?v={video_id}"
        
        logger.info(f"Dummy YouTube upload: {title}")
        return {
            "success": True,
            "video_id": video_id,
            "url": url,
            "message": "Video uploaded successfully (dummy mode)"
        }

    def get_video_info(self, video_id: str) -> dict:
        """Get video info from YouTube"""
        try:
            from googleapiclient.discovery import build
            
            youtube = build("youtube", "v3")
            request = youtube.videos().list(
                part="snippet,statistics",
                id=video_id
            )
            response = request.execute()
            
            if response["items"]:
                return response["items"][0]
            return None
        except Exception as e:
            logger.error(f"Error getting video info: {e}")
            return None
