from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from uuid import UUID
from typing import List, Optional
import random
from app.db.database import get_db
from app.db.models import User, Project, Progression, ChordEvent, Chord, ChordQuality
from app.core.dependencies import get_current_user

router = APIRouter()


class SuggestionRequest(BaseModel):
    current_event_id: Optional[UUID] = None
    seed: Optional[int] = None
    constraints: Optional[dict] = None


class SuggestionResponse(BaseModel):
    chord: dict
    explanation: str
    score: float


# Circle of fifths relationships
CIRCLE_OF_FIFTHS = ["C", "G", "D", "A", "E", "B", "F#", "C#", "G#", "D#", "A#", "F"]
CIRCLE_OF_FIFTHS_FLATS = ["C", "F", "Bb", "Eb", "Ab", "Db", "Gb", "Cb", "Fb", "Bbb", "Ebb", "Abb"]


def get_note_index(note: str) -> int:
    """Get index in circle of fifths (normalize to sharps)."""
    note_base = note.replace("#", "").replace("b", "").upper()
    if "#" in note:
        try:
            return CIRCLE_OF_FIFTHS.index(note)
        except ValueError:
            return 0
    elif "b" in note:
        # Map flats to sharps
        flat_map = {"Bb": "A#", "Eb": "D#", "Ab": "G#", "Db": "C#", "Gb": "F#"}
        if note in flat_map:
            note = flat_map[note]
        try:
            return CIRCLE_OF_FIFTHS.index(note)
        except ValueError:
            return 0
    else:
        try:
            return CIRCLE_OF_FIFTHS.index(note)
        except ValueError:
            return 0


def circle_of_fifths_score(root1: str, root2: str) -> float:
    """Calculate circle of fifths relationship score (0-1, higher is closer)."""
    idx1 = get_note_index(root1)
    idx2 = get_note_index(root2)
    distance = min(abs(idx1 - idx2), 12 - abs(idx1 - idx2))
    # Closer = higher score (inverse distance)
    return 1.0 / (distance + 1)


def functional_harmony_score(chord_quality: str, position: int, key: str) -> float:
    """Score based on functional harmony (I, IV, V relationships)."""
    # Simple heuristic: in major key, I, IV, V are strong
    # In minor key, i, iv, V are strong
    is_minor = key.endswith("m") or key.endswith("min")
    
    if position == 0:  # Tonic
        return 1.0
    elif position == 4:  # Subdominant
        return 0.8
    elif position == 7:  # Dominant
        return 0.9
    else:
        return 0.5


def generate_suggestions(
    current_chord: Optional[Chord],
    progression: Progression,
    seed: Optional[int],
    db: Session
) -> List[SuggestionResponse]:
    """Generate deterministic chord suggestions."""
    if seed is not None:
        random.seed(seed)
    else:
        random.seed(42)  # Default seed

    key = progression.key_signature
    key_root = key.replace("m", "").replace("min", "").replace("maj", "")

    # Get all possible chords
    all_roots = CIRCLE_OF_FIFTHS
    all_qualities = [q.value for q in ChordQuality]

    suggestions = []

    for root in all_roots:
        for quality in all_qualities:
            # Ensure quality is lowercase string (should already be from q.value, but be explicit)
            quality_str = str(quality).lower()
            
            # Calculate scores
            cof_score = 0.5
            if current_chord:
                cof_score = circle_of_fifths_score(current_chord.root, root)

            # Functional harmony (simplified)
            root_idx = get_note_index(root)
            key_idx = get_note_index(key_root)
            position = (root_idx - key_idx) % 12
            func_score = functional_harmony_score(quality_str, position, key)

            # Combined score
            total_score = (cof_score * 0.6) + (func_score * 0.4)

            # Add some randomness for variety (deterministic with seed)
            random_factor = random.random() * 0.2
            total_score += random_factor

            chord_data = {
                "root": root,
                "quality": quality_str,  # Explicitly use lowercase string
                "extensions": None,
                "bass_note": None,
            }

            explanation = f"Circle of fifths: {cof_score:.2f}, Functional: {func_score:.2f}"

            suggestions.append(SuggestionResponse(
                chord=chord_data,
                explanation=explanation,
                score=total_score
            ))

    # Sort by score (descending)
    suggestions.sort(key=lambda x: x.score, reverse=True)

    # Return top 10
    return suggestions[:10]


@router.post("/{project_id}/suggestions/next", response_model=List[SuggestionResponse])
async def get_suggestions(
    project_id: UUID,
    request: SuggestionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify ownership
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.owner_id == current_user.id
    ).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    progression = db.query(Progression).filter(Progression.project_id == project_id).first()
    if not progression:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Progression not found"
        )

    # Require key signature to be set
    if not progression.key_signature or progression.key_signature.strip() == "":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Key signature must be set before generating suggestions. Please set the key in Project Settings."
        )

    # Get current chord if event_id provided
    current_chord = None
    if request.current_event_id:
        event = db.query(ChordEvent).filter(ChordEvent.id == request.current_event_id).first()
        if event:
            current_chord = event.chord
    else:
        # Get last chord in progression
        last_event = db.query(ChordEvent).filter(
            ChordEvent.progression_id == progression.id
        ).order_by(
            ChordEvent.start_bar.desc(),
            ChordEvent.start_beat.desc()
        ).first()
        if last_event:
            current_chord = last_event.chord

    suggestions = generate_suggestions(
        current_chord,
        progression,
        request.seed,
        db
    )

    return suggestions

