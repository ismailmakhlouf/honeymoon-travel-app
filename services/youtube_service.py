"""
YouTube Transcript Service - Extracts transcripts from YouTube videos.
"""

import re
from typing import Dict, Any, List, Optional
from youtube_transcript_api import YouTubeTranscriptApi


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


def get_transcript(url: str, language: str = "en") -> Dict[str, Any]:
    """
    Extract transcript from a YouTube video URL.

    Args:
        url: YouTube video URL or video ID.
        language: Preferred language code (default: "en").

    Returns:
        Dict with video_id, segments (timestamped), and full_text.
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

    return {
        "video_id": video_id,
        "language": language,
        "segment_count": len(segments),
        "segments": segments,
        "full_text": " ".join(full_text_parts),
    }
