"""
YouTube Routes - API endpoints for YouTube transcript extraction.
"""

import traceback
from typing import Any, Dict, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from services.youtube_service import get_transcript


router = APIRouter(prefix="/api/youtube", tags=["youtube"])


class TranscriptRequest(BaseModel):
    url: str
    language: Optional[str] = "en"


@router.post("/transcript")
def extract_transcript(req: TranscriptRequest) -> Dict[str, Any]:
    """Extract the transcript from a YouTube video."""
    try:
        result = get_transcript(req.url, language=req.language)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print("=" * 60)
        print("YOUTUBE TRANSCRIPT ERROR:")
        print(traceback.format_exc())
        print("=" * 60)
        raise HTTPException(status_code=500, detail=str(e))
