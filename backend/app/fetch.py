import os, asyncio, aiosqlite
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, NoTranscriptFound
from googleapiclient.discovery import build

YOUTUBE_API_KEY = os.environ.get("YOUTUBE_API_KEY")
# CHANNEL IDS - Timesix and T6 Archives
CHANNEL_IDS = {
    "t6_archives": "UCQLSgJNHu32DO-v3LxPqATA",
    "timesix": "UCfqkgn2K4nvUk6Ij5gGZ0VQ"
}
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "videos.db")
DB_PATH = os.path.abspath(DB_PATH)

def build_youtube():
    if not YOUTUBE_API_KEY:
        raise RuntimeError("YOUTUBE_API_KEY not set")
    return build("youtube", "v3", developerKey=YOUTUBE_API_KEY)

def fetch_all_videos_from_channel(channel_id: str):
    youtube = build_youtube()
    ch = youtube.channels().list(id=channel_id, part="contentDetails").execute()
    uploads = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    videos = []
    pageToken = None
    while True:
        res = youtube.playlistItems().list(
            playlistId=uploads, part="snippet", maxResults=50, pageToken=pageToken
        ).execute()
        for it in res["items"]:
            snip = it["snippet"]
            vid = snip["resourceId"]["videoId"]
            videos.append({
                "id": vid,
                "title": snip.get("title"),
                "description": snip.get("description"),
                "publishedAt": snip.get("publishedAt"),
                "thumbnail": snip.get("thumbnails", {}).get("high", {}).get("url")
            })
        pageToken = res.get("nextPageToken")
        if not pageToken:
            break
    return videos

async def video_exists(video_id: str) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT 1 FROM videos WHERE id = ?", (video_id,))
        row = await cur.fetchone()
    return row is not None

async def fetch_and_store_transcript(video, channel_label):
    vid = video["id"]
    try:
        raw = YouTubeTranscriptApi.get_transcript(vid, languages=['en'])
        full_text = " ".join([s.get("text","") for s in raw])
    except (TranscriptsDisabled, NoTranscriptFound):
        full_text = ""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO videos(id, channel, title, description, published_at, thumbnail) VALUES(?,?,?,?,?,?)",
            (vid, channel_label, video.get("title"), video.get("description"), video.get("publishedAt"), video.get("thumbnail"))
        )
        await db.execute(
            "INSERT OR REPLACE INTO transcripts(video_id, text) VALUES(?,?)",
            (vid, full_text)
        )
        await db.commit()
    print(f"Stored transcript for {vid} ({channel_label}) - {len(full_text)} chars")

async def refresh_all_channels():
    if not YOUTUBE_API_KEY:
        raise RuntimeError("YOUTUBE_API_KEY not set")
    for label, cid in CHANNEL_IDS.items():
        vids = fetch_all_videos_from_channel(cid)
        new_videos = []
        for v in vids:
            if not await video_exists(v['id']):
                new_videos.append(v)
        print(f"{label}: {len(new_videos)} new videos")
        for v in new_videos:
            await fetch_and_store_transcript(v, label)
