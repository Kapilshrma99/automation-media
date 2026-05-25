"""
Telegram Webhook Routes
"""
import logging
from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Video, VideoStatus
from app.schemas import TelegramWebhookRequest
from app.services.telegram_service import TelegramService
from app.config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

router = APIRouter(prefix="/api/telegram", tags=["telegram"])
logger = logging.getLogger(__name__)


def process_callback_query(callback_data: str, db: Session) -> dict:
    """Process Telegram callback query"""
    telegram_service = TelegramService(TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID)
    parsed = telegram_service.parse_callback_query(callback_data)
    
    if not parsed:
        return {"status": "error", "message": "Invalid callback data"}
    
    action = parsed["action"]
    video_id = parsed["video_id"]
    version = parsed.get("version", 1)
    
    try:
        video = db.query(Video).filter(Video.id == video_id).first()
        
        if not video:
            return {"status": "error", "message": "Video not found"}
        
        if action == "approve":
            video.status = VideoStatus.APPROVED
            db.commit()
            telegram_service.send_notification(
                f"✅ Video #{video_id} approved!\n"
                f"Ready for YouTube upload."
            )
            return {"status": "success", "action": "approved"}
        
        elif action == "reject":
            video.status = VideoStatus.REJECTED
            video.error_message = "Rejected via Telegram"
            db.commit()
            telegram_service.send_notification(
                f"❌ Video #{video_id} rejected.\n"
                f"You can regenerate it if needed."
            )
            return {"status": "success", "action": "rejected"}
        
        elif action == "regenerate":
            video.current_version += 1
            video.status = VideoStatus.PENDING
            db.commit()
            
            # TODO: Trigger regeneration task
            telegram_service.send_notification(
                f"🔄 Video #{video_id} regeneration started (version {video.current_version})."
            )
            return {"status": "success", "action": "regenerating"}
        
        else:
            return {"status": "error", "message": f"Unknown action: {action}"}
    
    except Exception as e:
        logger.error(f"Error processing callback: {e}")
        return {"status": "error", "message": str(e)}


@router.post("/webhook")
async def telegram_webhook(
    request: TelegramWebhookRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Telegram webhook endpoint
    Receives updates from Telegram bot
    """
    try:
        logger.debug(f"Telegram webhook received: {request.update_id}")
        
        # Handle callback queries (button clicks)
        if request.callback_query:
            callback_query = request.callback_query
            callback_data = callback_query.get("data", "")
            callback_query_id = callback_query.get("id", "")
            
            logger.info(f"Processing callback query: {callback_data}")
            
            # Process in background
            result = process_callback_query(callback_data, db)
            
            # Answer callback query to remove loading state
            telegram_service = TelegramService(TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID)
            if result["status"] == "success":
                action_text = result["action"].replace("_", " ").title()
                telegram_service.answer_callback_query(
                    callback_query_id,
                    f"✓ {action_text}",
                    show_alert=False
                )
            else:
                telegram_service.answer_callback_query(
                    callback_query_id,
                    f"Error: {result['message']}",
                    show_alert=True
                )
        
        # Handle regular messages
        elif request.message:
            message = request.message
            text = message.get("text", "")
            
            logger.info(f"Message received: {text}")
            
            # You can add message handling here if needed
            # For now, we just log it
        
        return {"status": "ok"}
    
    except Exception as e:
        logger.error(f"Error in Telegram webhook: {e}")
        # Don't raise - Telegram needs a 200 response
        return {"status": "ok", "error": str(e)}
