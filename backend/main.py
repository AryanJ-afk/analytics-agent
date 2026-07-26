from contextlib import asynccontextmanager
from sqlalchemy import text
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.db import bootstrap, readonly_engine
from backend.routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    bootstrap()
    with readonly_engine.connect() as conn:
        print("READONLY ->", conn.execute(text("SELECT current_user, current_database()")).fetchone())
    yield


app = FastAPI(title="NL Analytics", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)