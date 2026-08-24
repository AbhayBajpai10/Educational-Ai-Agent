from fastapi import FastAPI, Depends, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text, select
from app.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from app.config import settings
from app.auth.jwt import create_access_token
from app.auth.oauth import oauth
from starlette.middleware.sessions import SessionMiddleware
from app.models.identity import Identity
from app.auth.dependencies import get_current_identity
from app.agent.llm import llm
from app.routes.chat import router as chat_router
from app.agent.classifier import educational_classifier
from app.agent.graph import chat_graph
from app.rag.chunker import split_documents
from app.rag.loader import load_pdf
from app.rag.ingestion import ingest_pdf
from app.exception import AppException

app = FastAPI(title=settings.app_name)
app.include_router(chat_router)
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.jwt_secret_key
)

@app.exception_handler(AppException)
async def app_exception_handler(
    request: Request,
    exc: AppException,
):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message,
            }
        },
    )

@app.get("/health")
async def health(db:AsyncSession= Depends(get_db) ):
    # FastAPI request aayi → SQLAlchemy PostgreSQL se connection lega
    result = await db.execute(text("SELECT 1"))
    return {"status": "ok", "app": settings.app_name, "environment": settings.environment, "database": result.scalar(),}

@app.get("/auth/google")
async def google_login(request: Request):
    redirect_url=request.url_for("google_callback")
    return await oauth.google.authorize_redirect(
        request,
        redirect_url,
    )

@app.get("/auth/google/callback")
async def google_callback(request: Request, db: AsyncSession= Depends(get_db)):
    token = await oauth.google.authorize_access_token(request)

    user_info = token["userinfo"]
    google_sub = user_info["sub"]
    email = user_info["email"]

    result = await db.execute(
        select(Identity).where(
            Identity.google_sub==google_sub
        )
    )
    identity = result.scalar_one_or_none()
    if identity is None:
        identity = Identity(
            google_sub=google_sub,
            email=email,
        )

        db.add(identity)
        await db.commit()
        await db.refresh(identity)

    access_token = create_access_token(identity.id)
    return {
        "access_token": access_token,
        "token_type": "bearer",
    }
    
@app.get("/auth/me")
async def get_me(
    identity: Identity = Depends(get_current_identity),
):
    return {
        "id": identity.id,
        "email": identity.email,
    }
    

from app.agent.llm import llm


@app.get("/test-ai")
async def test_ai():
    response = await llm.ainvoke(
        "Explain what an operating system is in two sentences."
    )

    return {
        "response": response.content,
    }
    
@app.get("/test-classifier")
async def test_classifier(message: str):
    result = await educational_classifier.classify(message)

    return {
        "educational": result,
    }
    
    
@ app.get("/test-graph")
async def test_graph():
    result = await chat_graph.ainvoke(
        {
            "user_message": "Explain operating systems",
            "is_educational": None,
            "response": None,
            "history": [],
            "intent": None,
            "retrieved_context": [],
        }
    )

    return result





from app.rag.embeddings import embeddings


@app.get("/test-embedding")
async def test_embedding():
    vector = await embeddings.aembed_query(
        "What is a deadlock in operating systems?"
    )

    return {
        "dimension": len(vector),
        "first_values": vector[:5],
    }
    

@app.get("/test-pdf")
async def test_pdf():
    docs = load_pdf("app/documents/os.pdf")
    chunks = split_documents(docs)
    return {
        "pages": len(docs),
        "chunks": len(chunks),
        "first_chunk": chunks[0].page_content[:500],
        "first_chunk_metadata": chunks[0].metadata,
    }
    
    
@app.post("/test-ingest")
async def test_ingest(
    db: AsyncSession = Depends(get_db),
):
    return await ingest_pdf(
        db=db,
        file_path="app/documents/os.pdf",
        title="Operating Systems",
    )
    
    
    
from app.rag.retriever import retrieve_chunks


@app.get("/test-retrieval")
async def test_retrieval(
    query: str,
    db: AsyncSession = Depends(get_db),
):
    chunks = await retrieve_chunks(
        db=db,
        query=query,
    )

    return {
        "count": len(chunks),
        "chunks": [
            {
                "chunk_index": chunk.chunk_index,
                "content": chunk.content[:500],
            }
            for chunk in chunks
        ],
    }
    
    
    
    
from app.agent.router import route_request
@app.get("/test-router")
async def test_router(message: str):
    decision = await route_request(message)

    return {
        "educational": decision.educational,
        "intent": decision.intent,
    }
    
    
from app.redis import redis_client

@app.get("/test-redis")
async def test_redis():
    await redis_client.set("test_key", "hello", ex=60)

    value = await redis_client.get("test_key")

    return {
        "redis": value,
    }