"""
Telegram Service - Handles sending videos to Telegram and webhook callbacks
"""
import logging
import os
import json
from typing import Optional
import requests

logger = logging.getLogger(__name__)


class TelegramService:
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{bot_token}"

    def send_video_for_approval(
        self,
        video_path: str,
        video_id: int,
        topic: str,
        script: str,
        version: int = 1
    ) -> bool:
        """
        Send video to Telegram with approval buttons
        
        Args:
            video_path: Path to the video file
            video_id: Database video ID
            topic: Video topic
            script: Video script
            version: Version number
        
        Returns:
            True if sent successfully
        """
        if not self.bot_token or self.bot_token == "" or not self.chat_id:
            logger.warning("Telegram bot token or chat ID not configured")
            return False
        
        try:
            if not os.path.exists(video_path):
                logger.error(f"Video file not found: {video_path}")
                return False

            if os.path.getsize(video_path) == 0:
                logger.error(f"Video file is empty: {video_path}")
                return False
            
            # Send video
            with open(video_path, "rb") as video_file:
                files = {"video": video_file}
                
                # Create inline buttons
                reply_markup = {
                    "inline_keyboard": [
                        [
                            {"text": "✅ Approve", "callback_data": f"approve:{video_id}:{version}"},
                            {"text": "❌ Reject", "callback_data": f"reject:{video_id}:{version}"},
                        ],
                        [
                            {"text": "🔄 Regenerate", "callback_data": f"regenerate:{video_id}:{version}"},
                        ],
                    ]
                }
                
                caption = f"""📹 *New Video Ready for Review*

*Topic:* {topic}
*Version:* {version}

*Script:*
```
{script[:300]}...
```

Choose an action below:"""
                
                data = {
                    "chat_id": self.chat_id,
                    "caption": caption,
                    "parse_mode": "Markdown",
                    "reply_markup": json.dumps(reply_markup)
                }
                
                response = requests.post(
                    f"{self.base_url}/sendVideo",
                    files=files,
                    data=data,
                    timeout=30
                )
                
                if response.status_code == 200:
                    logger.info(f"Video sent to Telegram for approval: {video_id}")
                    return True
                else:
                    logger.error(f"Failed to send video to Telegram: {response.text}")
                    return False
        
        except Exception as e:
            logger.error(f"Error sending video to Telegram: {e}")
            return False

    def send_notification(self, message: str) -> bool:
        """Send a text notification to Telegram"""
        if not self.bot_token or self.bot_token == "":
            logger.warning("Telegram bot token not configured")
            return False
        
        try:
            data = {
                "chat_id": self.chat_id,
                "text": message,
                "parse_mode": "Markdown"
            }
            
            response = requests.post(
                f"{self.base_url}/sendMessage",
                json=data,
                timeout=10
            )
            
            if response.status_code == 200:
                logger.info("Notification sent to Telegram")
                return True
            else:
                logger.error(f"Failed to send notification: {response.text}")
                return False
        except Exception as e:
            logger.error(f"Error sending Telegram notification: {e}")
            return False

    def parse_callback_query(self, callback_data: str) -> dict:
        """
        Parse callback query data
        Format: action:video_id:version
        """
        try:
            parts = callback_data.split(":")
            if len(parts) >= 2:
                return {
                    "action": parts[0],
                    "video_id": int(parts[1]),
                    "version": int(parts[2]) if len(parts) > 2 else 1
                }
        except (ValueError, IndexError) as e:
            logger.error(f"Error parsing callback data: {e}")
        
        return None

    def answer_callback_query(self, callback_query_id: str, text: str, show_alert: bool = False) -> bool:
        """Answer a callback query"""
        if not self.bot_token:
            return False
        
        try:
            data = {
                "callback_query_id": callback_query_id,
                "text": text,
                "show_alert": show_alert
            }
            
            response = requests.post(
                f"{self.base_url}/answerCallbackQuery",
                json=data,
                timeout=10
            )
            
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Error answering callback query: {e}")
            return False
