from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from core.config import settings

embeddings = HuggingFaceEmbeddings(model_name=settings.EMBEDDING_MODEL)

vector_db = Chroma(
    persist_directory=settings.PERSIST_DIRECTORY,
    embedding_function=embeddings
)