"""
YouTube Routes - API endpoints for YouTube transcript extraction,
summarization, bookmarking, and batch processing.
"""

import traceback
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from services.youtube_service import (
    get_transcript,
    summarize_transcript,
    save_bookmark,
    get_bookmarks,
    get_bookmark,
    delete_bookmark,
)

router = APIRouter(prefix="/api/youtube", tags=["youtube"])


# ---------------------------------------------------------------------------
# Request / response models
# ---------------------------------------------------------------------------

class TranscriptRequest(BaseModel):
    url: str
    language: Optional[str] = "en"


class SummarizeRequest(BaseModel):
    url: str
    language: Optional[str] = "en"
    save_bookmark: Optional[bool] = False
    tags: Optional[List[str]] = None


class BatchRequest(BaseModel):
    urls: List[str]
    language: Optional[str] = "en"
    summarize: Optional[bool] = True
    save_bookmarks: Optional[bool] = False
    tags: Optional[List[str]] = None


class CalendarEvent(BaseModel):
    title: str
    description: Optional[str] = ""
    suggested_date: Optional[str] = None


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.post("/transcript")
def extract_transcript(req: TranscriptRequest) -> Dict[str, Any]:
    """Extract the raw transcript from a YouTube video."""
    try:
        return get_transcript(req.url, language=req.language)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        _log(e)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/summarize")
def summarize_video(req: SummarizeRequest) -> Dict[str, Any]:
    """
    Extract transcript, summarize with AI, extract action items.
    Optionally save as a bookmark.
    """
    try:
        transcript = get_transcript(req.url, language=req.language)
        summary = summarize_transcript(transcript["full_text"], transcript.get("title", ""))

        result = {**transcript, **summary}

        if req.save_bookmark:
            bm = save_bookmark(result, tags=req.tags)
            result["bookmark_id"] = bm["id"]

        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        _log(e)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/batch")
def batch_process(req: BatchRequest) -> Dict[str, Any]:
    """
    Process multiple YouTube URLs at once.
    Returns results for each URL (transcript + optional summary).
    """
    results: List[Dict[str, Any]] = []
    errors: List[Dict[str, str]] = []

    for url in req.urls:
        try:
            transcript = get_transcript(url, language=req.language)
            entry: Dict[str, Any] = {**transcript}

            if req.summarize:
                summary = summarize_transcript(transcript["full_text"], transcript.get("title", ""))
                entry.update(summary)

            if req.save_bookmarks:
                bm = save_bookmark(entry, tags=req.tags)
                entry["bookmark_id"] = bm["id"]

            # Drop heavy segment data in batch to keep response lean
            entry.pop("segments", None)
            results.append(entry)
        except Exception as e:
            errors.append({"url": url, "error": str(e)})

    return {
        "processed": len(results),
        "failed": len(errors),
        "results": results,
        "errors": errors,
    }


@router.get("/bookmarks")
def list_bookmarks(tag: Optional[str] = None) -> List[Dict[str, Any]]:
    """List all saved bookmarks, optionally filtered by tag."""
    return get_bookmarks(tag)


@router.get("/bookmarks/{bookmark_id}")
def read_bookmark(bookmark_id: str) -> Dict[str, Any]:
    """Get a single bookmark by ID."""
    bm = get_bookmark(bookmark_id)
    if not bm:
        raise HTTPException(status_code=404, detail="Bookmark not found")
    return bm


@router.delete("/bookmarks/{bookmark_id}")
def remove_bookmark(bookmark_id: str) -> Dict[str, str]:
    """Delete a bookmark."""
    if not delete_bookmark(bookmark_id):
        raise HTTPException(status_code=404, detail="Bookmark not found")
    return {"status": "deleted"}


@router.post("/calendar-events")
def extract_calendar_events(req: SummarizeRequest) -> Dict[str, Any]:
    """
    Extract action items from a video and format them as calendar events.
    Returns events ready to be added to Apple Calendar via Shortcuts.
    """
    try:
        transcript = get_transcript(req.url, language=req.language)
        summary = summarize_transcript(transcript["full_text"], transcript.get("title", ""))

        events = []
        for item in summary.get("action_items", []):
            events.append({
                "title": item.get("title", ""),
                "description": f"{item.get('description', '')}\n\nFrom: {transcript.get('title', req.url)}",
                "url": transcript.get("url", req.url),
                "suggested_date": item.get("suggested_date"),
            })

        return {
            "video_title": transcript.get("title", ""),
            "video_url": transcript.get("url", ""),
            "summary": summary.get("summary", ""),
            "events": events,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        _log(e)
        raise HTTPException(status_code=500, detail=str(e))


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _log(e: Exception):
    print("=" * 60)
    print("YOUTUBE ERROR:")
    print(traceback.format_exc())
    print("=" * 60)
