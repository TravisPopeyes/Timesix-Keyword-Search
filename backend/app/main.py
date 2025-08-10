from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from . import search, fetch
import os, asyncio

app = FastAPI(title="YouTube Transcript Search API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/search")
async def search_api(q: str = Query(..., min_length=1), page: int = 1, per_page: int = 20):
    return await search.search_transcripts(q=q, page=page, per_page=per_page)

@app.post("/refresh")
async def refresh_api():
    # kick off background refresh (waits for completion)
    api_key = os.environ.get("YOUTUBE_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="YOUTUBE_API_KEY not set in environment")
    # Run the refresh (progressive)
    await fetch.refresh_all_channels()
    return {"status": "ok", "message": "refresh completed"}
