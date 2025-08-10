import aiosqlite, os, math
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "videos.db")
DB_PATH = os.path.abspath(DB_PATH)

async def ensure_db():
    import aiosqlite
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executescript("""PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS videos (
            id TEXT PRIMARY KEY,
            channel TEXT,
            title TEXT,
            description TEXT,
            published_at TEXT,
            thumbnail TEXT
        );
        CREATE VIRTUAL TABLE IF NOT EXISTS transcripts USING fts5(
            video_id, text, tokenize = 'porter'
        );
        """)
        await db.commit()

async def search_transcripts(q: str, page: int =1, per_page: int =20):
    await ensure_db()
    offset = (page-1)*per_page
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT count(*) FROM transcripts WHERE text MATCH ?", (q,))
        total_row = await cur.fetchone()
        total = total_row[0] if total_row else 0
        cur = await db.execute(
            """SELECT v.id, v.title, v.thumbnail,
                substr(t.text, instr(lower(t.text), lower(?)) - 80, 160) as snippet
               FROM transcripts t
               JOIN videos v ON v.id = t.video_id
               WHERE t.text MATCH ?
               LIMIT ? OFFSET ?""",
            (q, q, per_page, offset)
        )
        rows = await cur.fetchall()
    results = []
    for r in rows:
        results.append({
            "id": r[0],
            "title": r[1],
            "thumbnail": r[2],
            "snippet": (r[3] or "").replace("\n"," ")
        })
    return {"results": results, "total": total, "page": page, "per_page": per_page}
