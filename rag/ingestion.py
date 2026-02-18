import os
import tempfile
from typing import List, Tuple
from fastapi import UploadFile
from langchain_community.document_loaders import PyPDFLoader, TextLoader, UnstructuredWordDocumentLoader, CSVLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from . import vector_db  # سننشئه لاحقًا
from core.config import settings
def process_uploaded_files(files: List[UploadFile]) -> Tuple[List[str], List[Document]]:
    temp_paths = []
    all_docs = []

    for file in files:
        ext = os.path.splitext(file.filename)[1].lower()
        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
            tmp.write(file.file.read())
            temp_paths.append(tmp.name)

        if ext == ".pdf":
            loader = PyPDFLoader(tmp.name)
        elif ext in (".txt", ".text"):
            loader = TextLoader(tmp.name)
        elif ext == ".docx":
            loader = UnstructuredWordDocumentLoader(tmp.name)
        elif ext == ".csv":
            loader = CSVLoader(tmp.name)
        else:
            continue

        try:
            docs = loader.load()
            for doc in docs:
                doc.metadata["source_file"] = file.filename
            all_docs.extend(docs)
        except Exception as e:
            print(f"Error loading {file.filename}: {e}")

    if not all_docs:
        return temp_paths, []

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
    )
    chunks = splitter.split_documents(all_docs)

    if chunks:
        vector_db.add_documents(chunks)

    # تنظيف الملفات المؤقتة (اختياري – ممكن تتركها لو عايز debug)
    # for path in temp_paths:
    #     os.unlink(path)

    return temp_paths, all_docs