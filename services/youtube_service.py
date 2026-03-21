"""
YouTube Transcript Service - Extracts transcripts, summarizes, and extracts
action items from YouTube videos.
"""

import os
import re
import json
import uuid
import urllib.request
import urllib.error
import base64
from datetime import datetime
from typing import Dict, Any, List, Optional
from youtube_transcript_api import YouTubeTranscriptApi


# ---------------------------------------------------------------------------
# In-memory bookmark store (swap for a DB in production)
# ---------------------------------------------------------------------------
_bookmarks: Dict[str, Dict[str, Any]] = {}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def extract_video_id(url: str) -> Optional[str]:
    """Extract the video ID from various YouTube URL formats."""
    patterns = [
        r'(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/embed/|youtube\.com/v/|youtube\.com/shorts/)([a-zA-Z0-9_-]{11})',
        r'^([a-zA-Z0-9_-]{11})$',
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def _get_video_title(video_id: str) -> str:
    """Best-effort fetch of the video title via oembed (no API key needed)."""
    try:
        oembed_url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={video_id}&format=json"
        req = urllib.request.Request(oembed_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("title", "")
    except Exception:
        return ""


# ---------------------------------------------------------------------------
# Core transcript extraction
# ---------------------------------------------------------------------------

def get_transcript(url: str, language: str = "en") -> Dict[str, Any]:
    """
    Extract transcript from a YouTube video URL.

    Returns dict with video_id, title, segments (timestamped), and full_text.
    """
    video_id = extract_video_id(url)
    if not video_id:
        raise ValueError(f"Could not extract a valid YouTube video ID from: {url}")

    ytt_api = YouTubeTranscriptApi()
    transcript = ytt_api.fetch(video_id, languages=[language])

    segments: List[Dict[str, Any]] = []
    full_text_parts: List[str] = []

    for snippet in transcript.snippets:
        segments.append({
            "start": snippet.start,
            "duration": snippet.duration,
            "text": snippet.text,
        })
        full_text_parts.append(snippet.text)

    title = _get_video_title(video_id)

    return {
        "video_id": video_id,
        "url": f"https://www.youtube.com/watch?v={video_id}",
        "title": title,
        "language": language,
        "segment_count": len(segments),
        "segments": segments,
        "full_text": " ".join(full_text_parts),
    }


# ---------------------------------------------------------------------------
# LLM-powered summarization (reuses Databricks LLM like the travel planner)
# ---------------------------------------------------------------------------

def _call_llm(system_prompt: str, user_prompt: str, max_tokens: int = 1500) -> str:
    """Call the Databricks LLM endpoint. Returns raw response text."""
    host = os.getenv("DATABRICKS_HOST", "").strip("'\"").rstrip("/")
    client_id = os.getenv("DATABRICKS_CLIENT_ID", "").strip("'\"")
    client_secret = os.getenv("DATABRICKS_CLIENT_SECRET", "").strip("'\"")

    if not host or not client_id or not client_secret:
        raise RuntimeError("Databricks LLM credentials not configured")

    # Get OAuth token
    creds = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()
    token_data = urllib.parse.urlencode({"grant_type": "client_credentials", "scope": "all-apis"}).encode()
    token_req = urllib.request.Request(
        f"{host}/oidc/v1/token",
        data=token_data,
        headers={"Authorization": f"Basic {creds}", "Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    with urllib.request.urlopen(token_req, timeout=10) as resp:
        token = json.loads(resp.read().decode())["access_token"]

    # Call LLM
    payload = json.dumps({
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "max_tokens": max_tokens,
        "temperature": 0.4,
    }).encode()

    llm_req = urllib.request.Request(
        f"{host}/serving-endpoints/databricks-meta-llama-3-3-70b-instruct/invocations",
        data=payload,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(llm_req, timeout=60) as resp:
        result = json.loads(resp.read().decode())

    if "choices" in result:
        return result["choices"][0]["message"]["content"]
    if "predictions" in result:
        return result["predictions"][0]
    return str(result)


def summarize_transcript(transcript_text: str, title: str = "") -> Dict[str, Any]:
    """
    Summarise a transcript and extract action items using the LLM.

    Returns dict with summary, key_points, and action_items.
    """
    system_prompt = """You are a helpful assistant. Given a YouTube video transcript, produce a JSON response with:
{
  "summary": "A concise 2-4 sentence summary of the video",
  "key_points": ["bullet point 1", "bullet point 2", ...],
  "action_items": [
    {"title": "short action title", "description": "what to do", "suggested_date": null}
  ]
}
Action items are concrete tasks the viewer might want to act on (book something, research something, try something, etc.).
If there are no clear action items, return an empty list.
Return ONLY valid JSON."""

    context = f"Video title: {title}\n\n" if title else ""
    # Truncate to ~12k chars to stay within token limits
    truncated = transcript_text[:12000]
    user_prompt = f"{context}Transcript:\n{truncated}"

    raw = _call_llm(system_prompt, user_prompt)

    # Parse JSON from response
    try:
        return json.loads(raw.strip())
    except json.JSONDecodeError:
        # Try extracting JSON block
        if "{" in raw and "}" in raw:
            try:
                start = raw.index("{")
                end = raw.rindex("}") + 1
                return json.loads(raw[start:end])
            except (ValueError, json.JSONDecodeError):
                pass
    # Fallback
    return {"summary": raw.strip(), "key_points": [], "action_items": []}


# ---------------------------------------------------------------------------
# Bookmark management
# ---------------------------------------------------------------------------

def save_bookmark(video_data: Dict[str, Any], tags: Optional[List[str]] = None) -> Dict[str, Any]:
    """Save a video transcript + summary as a bookmark. Returns the bookmark."""
    bookmark_id = str(uuid.uuid4())[:8]
    bookmark = {
        "id": bookmark_id,
        "video_id": video_data.get("video_id"),
        "url": video_data.get("url"),
        "title": video_data.get("title", ""),
        "summary": video_data.get("summary", ""),
        "key_points": video_data.get("key_points", []),
        "action_items": video_data.get("action_items", []),
        "full_text": video_data.get("full_text", ""),
        "tags": tags or [],
        "created_at": datetime.utcnow().isoformat(),
    }
    _bookmarks[bookmark_id] = bookmark
    return bookmark


def get_bookmarks(tag: Optional[str] = None) -> List[Dict[str, Any]]:
    """Return all bookmarks, optionally filtered by tag."""
    bms = list(_bookmarks.values())
    if tag:
        bms = [b for b in bms if tag.lower() in [t.lower() for t in b.get("tags", [])]]
    return sorted(bms, key=lambda b: b["created_at"], reverse=True)


def get_bookmark(bookmark_id: str) -> Optional[Dict[str, Any]]:
    """Return a single bookmark by ID."""
    return _bookmarks.get(bookmark_id)


def delete_bookmark(bookmark_id: str) -> bool:
    """Delete a bookmark. Returns True if found and deleted."""
    return _bookmarks.pop(bookmark_id, None) is not None
