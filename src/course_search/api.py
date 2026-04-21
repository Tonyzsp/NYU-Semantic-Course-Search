from __future__ import annotations

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .embedding import load_embedding_model
from .search_index import SearchIndex, load_index

INDEX_PATH = os.getenv("INDEX_PATH", "data/course_index.json")


class SearchRequest(BaseModel):
    query: str = Field(min_length=1)
    top_k: int = Field(default=10, ge=1, le=50)


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.index = load_index(INDEX_PATH)
    app.state.model = load_embedding_model(app.state.index.model_name)
    yield


app = FastAPI(title="NYU Semantic Course Search API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {"ok": True, "index_loaded": hasattr(app.state, "index")}


@app.post("/search")
def search(payload: SearchRequest) -> dict:
    if not hasattr(app.state, "index") or not hasattr(app.state, "model"):
        raise HTTPException(status_code=503, detail="Index not loaded")
    query_vec = app.state.model.encode([payload.query], normalize_embeddings=True, convert_to_numpy=True)[0]
    return {"query": payload.query, "results": app.state.index.search_with_vector(query_vec, top_k=payload.top_k)}

