# Chat/Telegram webhook endpoint for LangChain agent

from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from pydantic import BaseModel
import logging
import os
from telegram import Bot
from telegram.error import TelegramError

from database import get_db
from utils.auth import get_current_user
from agent.langchain_agent import process_message
from crud.user import get_user_by_telegram_id
from config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/chat", tags=["Chat Agent"])

# Initialize Telegram bot (loaded lazily)
_telegram_bot = None

def get_telegram_bot() -> Bot:
    """Get or create Telegram bot instance"""
    global _telegram_bot
    if _telegram_bot is None:
        telegram_token = os.getenv("TELEGRAM_BOT_TOKEN") or settings.telegram_bot_token
        if not telegram_token:
            raise ValueError("TELEGRAM_BOT_TOKEN not configured")
        _telegram_bot = Bot(token=telegram_token)
    return _telegram_bot


class ChatRequest(BaseModel):
    message: str
    thread_id: str = "default"
    
    class Config:
        json_schema_extra = {
            "example": {
                "message": "I bought 2kg tomatoes and 1 liter milk",
                "thread_id": "telegram-user123"
            }
        }


class ChatResponse(BaseModel):
    response: str
    thread_id: str


@router.post(
    "/message",
    response_model=ChatResponse,
    summary="Send message to AI assistant",
    description="Converse with Kleio AI assistant for inventory management"
)
async def send_message(
    request: ChatRequest,
    firebase_uid: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Send message to AI assistant and get response.
    
    The agent can:
    - Add items to inventory ("bought 2kg tomatoes")
    - Generate shopping lists ("what should I buy?")
    - Suggest recipes ("suggest a recipe")
    - Check inventory ("what do I have?")
    
    Maintains conversation context using thread_id.
    """
    
    if not request.message.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message cannot be empty"
        )
    
    logger.info(f"Chat message from {firebase_uid}: {request.message}")
    
    try:
        # Process message through LangChain agent
        response = await process_message(
            firebase_uid=firebase_uid,
            message=request.message,
            thread_id=request.thread_id
        )
        
        return ChatResponse(
            response=response,
            thread_id=request.thread_id
        )
        
    except Exception as e:
        logger.error(f"Error processing chat message: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process message: {str(e)}"
        )


# Telegram Webhook endpoint example
class TelegramUpdate(BaseModel):
    message: dict
    
    class Config:
        json_schema_extra = {
            "example": {
                "message": {
                    "from": {"id": 123456789, "first_name": "John"},
                    "chat": {"id": 123456789},
                    "text": "I bought tomatoes and milk"
                }
            }
        }


@router.post(
    "/webhook/telegram",
    summary="Telegram bot webhook",
    description="Receive messages from Telegram bot"
)
async def telegram_webhook(
    update: TelegramUpdate,
    db: Session = Depends(get_db),
    x_telegram_bot_api_secret_token: str = Header(None)
):
    """
    Telegram bot webhook endpoint.

    Flow:
    1. Telegram user sends message
    2. Telegram forwards to this webhook
    3. Map telegram_user_id to firebase_uid via users table
    4. LangChain agent processes message
    5. Response sent back to Telegram user via Bot API

    Security:
    - Validates webhook secret token if configured
    - Only processes messages from registered users
    """

    try:
        # Validate webhook secret if configured
        webhook_secret = os.getenv("TELEGRAM_WEBHOOK_SECRET") or getattr(settings, 'telegram_webhook_secret', None)
        if webhook_secret and x_telegram_bot_api_secret_token != webhook_secret:
            logger.warning("Invalid webhook secret token")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid webhook secret"
            )

        telegram_user_id = update.message.get("from", {}).get("id")
        chat_id = update.message.get("chat", {}).get("id")
        message_text = update.message.get("text", "")

        if not telegram_user_id or not message_text:
            logger.warning("Invalid update format - missing telegram_user_id or message_text")
            return {"status": "error", "message": "Invalid update format"}

        # Map telegram_user_id to firebase_uid using the users table
        user = get_user_by_telegram_id(db, telegram_user_id)

        if not user:
            logger.warning(f"Telegram user {telegram_user_id} not registered")
            # Send message to user asking them to register
            try:
                bot = get_telegram_bot()
                await bot.send_message(
                    chat_id=chat_id,
                    text="🔐 Your Telegram account is not linked yet.\n\n"
                         "To connect your account:\n"
                         "1. Go to https://kleio.ai/settings\n"
                         "2. Click 'Connect Telegram'\n"
                         "3. Use /start command to get your verification code"
                )
            except TelegramError as e:
                logger.error(f"Failed to send Telegram message: {e}")

            return {"status": "error", "message": "User not registered"}

        firebase_uid = user.firebase_uid
        thread_id = f"telegram-{telegram_user_id}"

        logger.info(f"Telegram message from {telegram_user_id} (firebase_uid: {firebase_uid}): {message_text}")

        # Process through LangChain agent
        response = await process_message(
            firebase_uid=firebase_uid,
            message=message_text,
            thread_id=thread_id
        )

        # Send response back to Telegram user
        try:
            bot = get_telegram_bot()
            await bot.send_message(
                chat_id=chat_id,
                text=response,
                parse_mode='MarkdownV2'
            )
            logger.info(f"Successfully sent response to Telegram user {telegram_user_id}")
        except TelegramError as e:
            logger.error(f"Failed to send Telegram message: {e}")
            # If MarkdownV2 parsing fails, try sending as plain text
            try:
                await bot.send_message(
                    chat_id=chat_id,
                    text=response
                )
                logger.info(f"Sent response as plain text to Telegram user {telegram_user_id}")
            except TelegramError as e2:
                logger.error(f"Failed to send plain text message: {e2}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"Failed to send response to Telegram: {str(e2)}"
                )

        return {
            "status": "success",
            "telegram_user_id": telegram_user_id,
            "firebase_uid": firebase_uid
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing Telegram webhook: {e}", exc_info=True)
        return {"status": "error", "message": str(e)}

