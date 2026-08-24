from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.exception import AppException
from app.models.conversation import Conversation
from app.models.message import Message

class ChatService:
    async def get_or_create_conversation(
        self,
        db: AsyncSession,
        identity_id: int,
        conversation_id: int|None,
    ):
        if conversation_id is not None:
            result=await db.execute(
                select(Conversation).where (
                    Conversation.id==conversation_id,
                    Conversation.identity_id==identity_id,
                )
            )
            conversation=result.scalar_one_or_none()
            if conversation is None:
                raise AppException(
                    message="Conversation not found",
                    status_code=404,
                    code="CONVERSATION_NOT_FOUND",
                )
            return conversation
        
        conversation=Conversation(
            identity_id=identity_id
        )
        db.add(conversation)
        await db.flush()
        return conversation
    
    
    
    async def get_conversation_history(
        self,
        db: AsyncSession,
        conversation_id: int,
    )->list[Message]:
        result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at)
    )
        return list(result.scalars().all())
    
    
    async def save_user_message(
        self,
        db: AsyncSession,
        conversation_id: int,
        content: str,
    ) -> Message:
        
        message = Message(
            conversation_id=conversation_id,
            role="user",
            content=content,
        )
        db.add(message)
        return message
    
    
    async def save_ai_message(
        self,
        db: AsyncSession,
        conversation_id: int,
        content: str,
    )->Message:
        msg=Message(
            conversation_id=conversation_id,
            role="assistant",
            content=content,
        )
        db.add(msg)
        return msg
    
chat_service = ChatService()
        