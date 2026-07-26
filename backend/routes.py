from fastapi import APIRouter, UploadFile, File
from backend.ingest import ingest_files
from backend.schema import get_schema
from backend.query import run_query
from backend.db import reset_schema
from pydantic import BaseModel


router = APIRouter()

class QueryRequest(BaseModel):
    question: str

@router.get("/health")
def health():
    return {"status": "ok"}

@router.post("/upload")
def upload(files: list[UploadFile] = File(...)):
    results = ingest_files(files)
    return {"results": results, "schema": get_schema()}

@router.get("/schema")
def schema():
    return get_schema()

@router.post("/query")
def query(req: QueryRequest):
    return run_query(req.question)

@router.post("/reset")
def reset():
    reset_schema()
    return {"status": "success"}