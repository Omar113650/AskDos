from langchain_core.prompts import ChatPromptTemplate
# from langchain.chains.combine_documents import create_stuff_documents_chain
# from langchain.chains import create_retrieval_chain
from langchain_groq import ChatGroq
# from langchain.chains.summarize import load_summarize_chain
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_classic.chains.summarize import load_summarize_chain













from core.config import settings
from . import vector_db

llm = ChatGroq(
    model=settings.LLM_MODEL,
    temperature=0.2,
    groq_api_key=settings.GROQ_API_KEY
)

retriever = vector_db.as_retriever(
    search_type="mmr",
    search_kwargs={"k": settings.RETRIEVER_K, "fetch_k": settings.RETRIEVER_FETCH_K}
)

SYSTEM_PROMPT = """أنت مساعد دقيق لتحليل الوثائق.
- أجب فقط بناءً على السياق المقدم.
- إذا كانت الإجابة موجودة جزئيًا، اشرح بناءً على المعلومات المتاحة.
- إذا لم تجد أي معلومات مرتبطة بالسؤال في السياق، قل: "المعلومات غير موجودة في الوثائق المرفوعة."
السياق: {context}"""

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("human", "{input}"),
])

question_answer_chain = create_stuff_documents_chain(llm, prompt)
rag_chain = create_retrieval_chain(retriever, question_answer_chain)

# للتلخيص
summarize_chain = load_summarize_chain(llm, chain_type="refine")