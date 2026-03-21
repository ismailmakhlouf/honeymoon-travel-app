# YouTube Transcript Extractor — Usage Guide

Extract transcripts from any YouTube video, get AI summaries, save bookmarks,
add action items to Google Calendar, and batch-process multiple videos at once.

---

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Start the server
python app.py
# → running at http://localhost:8000
```

---

## API Endpoints

All endpoints are under `/api/youtube`. Use any HTTP client (curl, Postman,
the Chrome extension, or the iOS Shortcut).

### 1. Get Raw Transcript

```bash
curl -X POST http://localhost:8000/api/youtube/transcript \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.youtube.com/watch?v=VIDEO_ID"}'
```

**Response:**
```json
{
  "video_id": "VIDEO_ID",
  "url": "https://www.youtube.com/watch?v=VIDEO_ID",
  "title": "Video Title",
  "segment_count": 142,
  "segments": [
    {"start": 0.0, "duration": 4.2, "text": "Hello everyone..."}
  ],
  "full_text": "Hello everyone..."
}
```

### 2. Summarise a Video

Returns the transcript plus an AI-generated summary, key points, and
action items. Optionally saves a bookmark.

```bash
curl -X POST http://localhost:8000/api/youtube/summarize \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.youtube.com/watch?v=VIDEO_ID",
    "save_bookmark": true,
    "tags": ["travel", "research"]
  }'
```

**Response includes:**
- `summary` — 2-4 sentence overview
- `key_points` — bullet list of main takeaways
- `action_items` — concrete tasks to act on
- `bookmark_id` — if `save_bookmark` was true

### 3. Get Calendar Events (Google Calendar)

Extracts action items and returns a clickable Google Calendar link for each
one. **No API key needed** — just open the link.

```bash
curl -X POST http://localhost:8000/api/youtube/calendar-events \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.youtube.com/watch?v=VIDEO_ID"}'
```

**Response:**
```json
{
  "video_title": "10 Best Maldives Resorts",
  "summary": "A guide to the top resorts...",
  "events": [
    {
      "title": "Research Soneva Fushi availability",
      "description": "Check dates and pricing...\nFrom video: 10 Best Maldives Resorts",
      "google_calendar_link": "https://calendar.google.com/calendar/render?action=TEMPLATE&text=Research+Soneva+Fushi..."
    }
  ]
}
```

**To add an event:** click (or open) the `google_calendar_link` — it opens
Google Calendar with the event pre-filled. Works on desktop and mobile.

### 4. Batch Process Multiple Videos

Send a list of URLs and get summaries for all of them in one call.
Great for the "I have 10 tabs open" use case.

```bash
curl -X POST http://localhost:8000/api/youtube/batch \
  -H "Content-Type: application/json" \
  -d '{
    "urls": [
      "https://www.youtube.com/watch?v=VIDEO1",
      "https://www.youtube.com/watch?v=VIDEO2",
      "https://www.youtube.com/watch?v=VIDEO3"
    ],
    "summarize": true,
    "save_bookmarks": true,
    "tags": ["batch"]
  }'
```

**Response:**
```json
{
  "processed": 3,
  "failed": 0,
  "results": [
    {"video_id": "VIDEO1", "title": "...", "summary": "...", "key_points": [...], "bookmark_id": "abc123"},
    {"video_id": "VIDEO2", "title": "...", "summary": "...", "key_points": [...], "bookmark_id": "def456"}
  ],
  "errors": []
}
```

### 5. Bookmarks

```bash
# List all bookmarks
curl http://localhost:8000/api/youtube/bookmarks

# Filter by tag
curl http://localhost:8000/api/youtube/bookmarks?tag=travel

# Get a specific bookmark
curl http://localhost:8000/api/youtube/bookmarks/abc123

# Delete a bookmark
curl -X DELETE http://localhost:8000/api/youtube/bookmarks/abc123
```

---

## Chrome Extension — Batch Summarise Open Tabs

For the "I have a bunch of YouTube tabs open and no time to watch them" use case.

### Install

1. Open `chrome://extensions` in Chrome
2. Enable **Developer mode** (top right)
3. Click **Load unpacked**
4. Select the `extensions/chrome-youtube-batch/` folder

### Use

1. Open several YouTube videos in tabs
2. Click the extension icon
3. Set your API URL (default: `http://localhost:8000`)
4. Click **Scan Open YouTube Tabs** — it finds all YouTube video tabs
5. Check/uncheck which ones to process
6. Click **Summarize Selected** — all videos are sent to the batch endpoint
7. Summaries appear in the popup; bookmarks are saved automatically

---

## iOS — Siri Shortcut (phone only)

The only Apple-specific piece: a 5-step Siri Shortcut so you can share a
YouTube link from your phone and get a summary.

See [`extensions/apple-shortcut-guide.md`](extensions/apple-shortcut-guide.md)
for step-by-step setup.

---

## Use Case Workflows

### "I'm listening to a video and want to capture it"

1. Share the YouTube link → **iOS Shortcut** or paste into curl/Postman
2. Calls `POST /api/youtube/summarize` with `save_bookmark: true`
3. You get the summary back instantly + it's saved as a bookmark
4. Call `POST /api/youtube/calendar-events` with the same URL
5. Click the `google_calendar_link` for each action item → added to your Google Calendar

### "I have 10 tabs open and no time to watch them all"

1. Click the **Chrome extension** icon
2. Scan → Select all → Summarize
3. Read the summaries in the popup
4. All videos are bookmarked — review later via `GET /api/youtube/bookmarks`

### "Hey Siri, summarise this video"

1. Set up the iOS Shortcut (one-time, 2 minutes)
2. Share any YouTube link from Safari/YouTube app → tap your shortcut
3. Or say "Hey Siri, summarise video" and paste the link
4. Summary shows up as an alert on your phone

---

## Configuration

| Env var | Required for | Default |
|---------|-------------|---------|
| `DATABRICKS_HOST` | AI summarization | — |
| `DATABRICKS_CLIENT_ID` | AI summarization | — |
| `DATABRICKS_CLIENT_SECRET` | AI summarization | — |

Transcript extraction works with **zero configuration** — no API keys needed.
Summarization requires the Databricks LLM credentials (same ones the travel
planner uses).

Google Calendar links work with **zero configuration** — they're just URLs.

---

## Supported YouTube URL Formats

All of these work:
- `https://www.youtube.com/watch?v=dQw4w9WgXcQ`
- `https://youtu.be/dQw4w9WgXcQ`
- `https://youtube.com/embed/dQw4w9WgXcQ`
- `https://youtube.com/shorts/dQw4w9WgXcQ`
- `dQw4w9WgXcQ` (just the video ID)
