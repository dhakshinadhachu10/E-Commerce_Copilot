from fastapi import APIRouter, Depends

from app.controllers.chat_controller import get_chat_service
from app.core.dependencies import get_current_user, get_optional_user
from app.core.rate_limit import rate_limit_dependency
from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
    ConfirmActionRequest,
    ConversationDetail,
    ConversationOut,
    FeedbackRequest,
    MessageOut,
)
from app.services.chat_service import ChatService

router = APIRouter(prefix="/chat", tags=["Shopping Copilot"])


@router.post(
    "/message",
    response_model=ChatResponse,
    dependencies=[Depends(rate_limit_dependency)],
    summary="Send a message to Shopping Copilot",
)
async def send_chat_message(
    payload: ChatRequest,
    current_user: dict | None = Depends(get_optional_user),
    service: ChatService = Depends(get_chat_service),
):
    user_id = str(current_user["_id"]) if current_user else None
    return await service.send_message(payload, user_id=user_id)


@router.get("/conversations", response_model=list[ConversationOut], summary="List user's copilot conversations")
async def list_conversations(
    current_user: dict = Depends(get_current_user),
    service: ChatService = Depends(get_chat_service),
):
    return await service.list_conversations(str(current_user["_id"]))


@router.get("/conversations/{conversation_id}", response_model=ConversationDetail, summary="Get conversation messages")
async def get_conversation(
    conversation_id: str,
    current_user: dict | None = Depends(get_optional_user),
    service: ChatService = Depends(get_chat_service),
):
    user_id = str(current_user["_id"]) if current_user else None
    return await service.get_conversation(conversation_id, user_id=user_id)


@router.post("/messages/{message_id}/feedback", response_model=MessageOut, summary="Record feedback on copilot reply")
async def submit_feedback(
    message_id: str,
    payload: FeedbackRequest,
    service: ChatService = Depends(get_chat_service),
):
    return await service.record_feedback(message_id, payload.feedback)


@router.post("/messages/{message_id}/action", response_model=MessageOut, summary="Confirm or dismiss copilot action")
async def handle_pending_action(
    message_id: str,
    payload: ConfirmActionRequest,
    current_user: dict | None = Depends(get_optional_user),
    service: ChatService = Depends(get_chat_service),
):
    user_id = str(current_user["_id"]) if current_user else None
    return await service.handle_action(message_id, payload.confirm, user_id=user_id)
