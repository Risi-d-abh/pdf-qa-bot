from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from db.database import Base, engine
from routes.ask import router as ask_router
from routes.history import router as history_router
from routes.upload import router as upload_router


Base.metadata.create_all(bind=engine)

app = FastAPI(title="PDF Document Q&A Bot")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload_router)
app.include_router(ask_router)
app.include_router(history_router)


@app.get("/")
async def root() -> dict[str, str]:
    return {"message": "PDF Document Q&A Bot API"}