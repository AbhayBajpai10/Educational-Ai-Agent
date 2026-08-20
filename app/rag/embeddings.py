from langchain_google_genai import GoogleGenerativeAIEmbeddings

from app.config import settings


embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",
    google_api_key=settings.gemini_api_key,
    output_dimensionality=768,
)