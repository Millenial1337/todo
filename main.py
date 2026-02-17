from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.database import database
from backend.routers import tasks, categories
import uvicorn


@asynccontextmanager
async def lifespan(app: FastAPI):
    await database.connect()
    print("База данных подключена")
    yield
    await database.disconnect()
    print("База данных отключена")


app = FastAPI(
    title="Todo API",
    description="API для управления задачами на FastAPI",
    version="1.0.0",
    docs_url="/swagger",
    redoc_url="/redoc",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tasks.router)
app.include_router(categories.router)


@app.get("/")
async def root():
    return {
        "message": "Todo API",
        "docs": "/swagger",
        "alternative_docs": "/redoc"
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
