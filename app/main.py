from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .database import create_post, delete_post, get_post, init_db, list_posts, seed_posts, update_post


class PostPayload(BaseModel):
    title: str = Field(min_length=3, max_length=120)
    excerpt: str = Field(min_length=5, max_length=220)
    content: str = Field(min_length=10)
    tags: str = Field(default="", max_length=160)


app = FastAPI(title="NekoBlog CMS API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FRONTEND = PROJECT_ROOT / "frontend"
app.mount("/static", StaticFiles(directory=FRONTEND), name="static")


@app.on_event("startup")
def startup():
    init_db()
    seed_posts()


@app.get("/")
def home():
    return FileResponse(FRONTEND / "index.html")


@app.get("/api/posts")
def api_list_posts():
    return {"posts": list_posts()}


@app.get("/api/posts/{post_id}")
def api_get_post(post_id: int):
    post = get_post(post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post


@app.post("/api/posts", status_code=201)
def api_create_post(payload: PostPayload):
    return create_post(payload)


@app.put("/api/posts/{post_id}")
def api_update_post(post_id: int, payload: PostPayload):
    if not get_post(post_id):
        raise HTTPException(status_code=404, detail="Post not found")
    return update_post(post_id, payload)


@app.delete("/api/posts/{post_id}", status_code=204)
def api_delete_post(post_id: int):
    if not delete_post(post_id):
        raise HTTPException(status_code=404, detail="Post not found")
    return None
