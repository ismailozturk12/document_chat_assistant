from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import auth, pdf, chat
from app.config import settings

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Document Chat Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(pdf.router)
app.include_router(chat.router)

@app.get("/")
async def root():
    return {"message": "Document Chat Assistant API"}
