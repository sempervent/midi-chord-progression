from fastapi import APIRouter
from app.db.models import ChordQuality

router = APIRouter()


@router.get("/chord-qualities")
async def get_chord_qualities():
    """Get the canonical list of chord qualities supported by the backend."""
    return {
        "qualities": [
            {
                "value": quality.value,
                "label": quality.name,
                "display": _format_quality_display(quality.value)
            }
            for quality in ChordQuality
        ]
    }


def _format_quality_display(quality: str) -> str:
    """Format quality for display in UI."""
    quality_map = {
        "maj": "Major",
        "min": "Minor",
        "dim": "Diminished",
        "aug": "Augmented",
        "sus2": "Sus2",
        "sus4": "Sus4",
    }
    return quality_map.get(quality, quality.title())

