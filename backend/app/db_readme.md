This backend uses a local SQLite database named `videos.db` placed in the repository root.
The FastAPI app will create the DB and FTS5 table automatically at startup if needed.

Environment variables:
- YOUTUBE_API_KEY : required to use the YouTube Data API for listing channel videos.

Endpoints:
- GET /search?q=your+term&page=1&per_page=20
- POST /refresh   -> fetches new videos and transcripts (progressive)
