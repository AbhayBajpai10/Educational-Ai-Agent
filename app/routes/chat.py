from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.agent.classifier import educational_classifier
from app.auth.dependencies import get_current_identity
from app.database import get_db
from app.models.identity import Identity
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat import chat_service
from app.agent.graph import chat_graph, ChatContext
import json


router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    identity: Identity = Depends(get_current_identity),
    db: AsyncSession = Depends(get_db),
):
    try:
          
        conversation=await chat_service.get_or_create_conversation(
            db=db,
            identity_id=identity.id,
            conversation_id=request.conversation_id,
        )
        
        await chat_service.save_user_message(
            db=db,
            conversation_id=conversation.id,
            content=request.message,
        )
        
        history = await chat_service.get_conversation_history(
        db=db,
        conversation_id=conversation.id,
        )   


        graph_result = await chat_graph.ainvoke(
            {
            "user_message": request.message,
            "history": history,
            "is_educational": None,
            "response": None,
            "intent": None,
            "retrieved_context": [],
            },
            context=ChatContext(db=db),
        )

        ai_response = graph_result["response"]
        
        await chat_service.save_ai_message(
        db=db,
        conversation_id=conversation.id,
        content=ai_response,
        )
        
        await db.commit()
        if graph_result["response_type"] == "quiz":
            content = json.loads(graph_result["response"])
        else:
            content = graph_result["response"]
        return ChatResponse(
            conversation_id=conversation.id,
            type=graph_result["response_type"],
            content=content,
        )
    
    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        )