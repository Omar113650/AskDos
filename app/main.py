from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# استخدم absolute import (بدون أي نقاط)
from api.endpoints import router

app = FastAPI(title="Smart Contract Assistant API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # غيّر لاحقًا للأمان
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")

@app.get("/health")
def health():
    return {"status": "ok"}