from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document_chunk import DocumentChunk
from app.rag.embeddings import embeddings


async def retrieve_chunks(
    db: AsyncSession,
    query: str,
    limit: int = 5,
) -> list[DocumentChunk]:

    query_embedding = await embeddings.aembed_query(query)

    distance = DocumentChunk.embedding.cosine_distance(
        query_embedding
    )

    result = await db.execute(
        select(DocumentChunk)
        .order_by(distance)
        .limit(limit)
    )

    return list(result.scalars().all())