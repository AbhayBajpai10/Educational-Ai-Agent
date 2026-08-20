from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.rag.chunker import split_documents
from app.rag.embeddings import embeddings
from app.rag.loader import load_pdf

async def ingest_pdf(db: AsyncSession, file_path:str, title: str):
    docs = load_pdf(file_path)
    chunks = split_documents(docs)
    
    docs=Document(
        title=title,
        source= file_path,
    )
    
    db.add(docs)
    await db.flush()
    
    texts=[chunk.page_content for chunk in chunks]
    vectors = await embeddings.aembed_documents(texts)
    
    for index, (chunk, vector) in enumerate(zip(chunks, vectors)):
        db.add(
            DocumentChunk(
                document_id=docs.id,
                content=chunk.page_content,
                chunk_index=index,
                embedding=vector,
            )
        )
    await db.commit()
    
    return {
        "document_id": docs.id,
        "chunks": len(chunks),
    }