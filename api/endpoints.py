from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List
from pydantic import BaseModel
from rag.ingestion import process_uploaded_files
from rag.chains import rag_chain, summarize_chain, vector_db
from evaluation.logger import evaluation_logger

router = APIRouter()

class Question(BaseModel):
    question: str

class AnswerResponse(BaseModel):
    answer: str
    sources: List[dict]

@router.post("/upload/", response_model=dict)
async def upload_files(files: List[UploadFile] = File(...)):
    if not files:
        raise HTTPException(400, "No files uploaded")
    
    temp_paths, _ = process_uploaded_files(files)
    filenames = [f.filename for f in files]
    return {"status": "success", "uploaded": filenames}

# @router.post("/ask/", response_model=AnswerResponse)
# async def ask_question(q: Question):
#     if not q.question.strip():
#         raise HTTPException(400, "Question cannot be empty")
    
#     try:
#         result = rag_chain.invoke({"input": q.question})
#         answer = result.get("answer", "لا يوجد رد متاح")
#         context_docs = result.get("context", [])
        
#         sources = [
#             {
#                 "file": doc.metadata.get("source_file", "غير معروف"),
#                 "page": doc.metadata.get("page", "?")
#             }
#             for doc in context_docs
#         ]
        
#         # تسجيل للـ evaluation
#         evaluation_logger.log(q.question, answer, sources)
        
#         return {"answer": answer, "sources": sources}
#     except Exception as e:
#         raise HTTPException(500, f"Error processing question: {str(e)}")



@router.post("/ask/", response_model=AnswerResponse)
async def ask_question(q: Question):
    try:
        print(f"سؤال جديد: {q.question}")  # ← عشان نشوف السؤال وصل ولا لأ
        
        result = rag_chain.invoke({"input": q.question})
        print("النتيجة من الـ chain:", result)  # ← مهم جدًا
        
        answer = result.get("answer", "لا يوجد رد متاح")
        context_docs = result.get("context", [])
        
        print(f"عدد الـ chunks المسترجعة: {len(context_docs)}")  # لو 0 يبقى المشكلة في الـ retrieval
        
        sources = [
            {
                "file": doc.metadata.get("source_file", "غير معروف"),
                "page": doc.metadata.get("page", "?")
            }
            for doc in context_docs
        ]
        
        evaluation_logger.log(q.question, answer, sources)
        
        return {"answer": answer, "sources": sources}
    
    except Exception as e:
        import traceback
        print("خطأ في /ask/:")
        traceback.print_exc()  # ← هيطبع الـ stack trace كامل في الـ terminal
        raise HTTPException(status_code=500, detail=f"خطأ داخلي: {str(e)}")










@router.post("/summary/")
async def get_summary():
    # هنا نحتاج نجيب كل الـ documents (مش مثالي، لكن للـ demo)
    # بديل بسيط: نلخص آخر 20-30 chunk
    try:
        docs = vector_db.get()["documents"][:35]  # crude way
        if not docs:
            return {"summary": "لا توجد وثائق للتلخيص"}
        
        # تحويل strings إلى Document objects إذا لزم
        from langchain_core.documents import Document
        doc_objects = [Document(page_content=t) for t in docs]
        
        summary = summarize_chain.invoke(doc_objects)
        text = summary.get("output_text", str(summary))
        return {"summary": text}
    except Exception as e:
        return {"summary": f"خطأ أثناء التلخيص: {str(e)}"}

@router.get("/metrics/")
async def get_metrics():
    return evaluation_logger.get_metrics()