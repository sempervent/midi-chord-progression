from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel, field_serializer, field_validator
from datetime import datetime
from uuid import UUID
from app.db.database import get_db
from app.db.models import User, Project, Progression, ChordEvent, Chord, Voicing, TempoEvent, ChordQuality
from app.core.dependencies import get_current_user

router = APIRouter()


class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None


class ProjectResponse(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    created_at: datetime
    updated_at: datetime

    @field_serializer('created_at', 'updated_at')
    def serialize_datetime(self, value: datetime, _info):
        return value.isoformat() if value else None

    class Config:
        from_attributes = True


class ChordEventCreate(BaseModel):
    chord_id: Optional[UUID] = None
    root: str
    quality: str
    extensions: Optional[str] = None
    bass_note: Optional[str] = None
    start_bar: int
    start_beat: int = 0
    start_tick: int = 0
    duration_bars: int = 1
    duration_beats: int = 0
    duration_ticks: int = 0
    notes: Optional[List[str]] = None  # Voicing notes

    @field_validator('quality')
    @classmethod
    def validate_quality(cls, v: str) -> str:
        """Ensure quality is a valid ChordQuality value and normalize to lowercase."""
        # Normalize to lowercase first
        v_lower = v.lower()
        valid_qualities = {q.value for q in ChordQuality}
        if v_lower not in valid_qualities:
            raise ValueError(
                f"Invalid chord quality '{v}'. Must be one of: {', '.join(sorted(valid_qualities))}"
            )
        return v_lower


class ChordEventResponse(BaseModel):
    id: UUID
    chord_id: UUID
    start_bar: int
    start_beat: int
    start_tick: int
    duration_bars: int
    duration_beats: int
    duration_ticks: int
    chord: dict
    voicing: Optional[dict] = None

    class Config:
        from_attributes = True


class ProgressionResponse(BaseModel):
    id: UUID
    name: str
    key_signature: str
    time_signature_numerator: int
    time_signature_denominator: int
    default_tempo: float
    created_at: datetime
    updated_at: datetime

    @field_serializer('created_at', 'updated_at')
    def serialize_datetime(self, value: datetime, _info):
        return value.isoformat() if value else None

    class Config:
        from_attributes = True


@router.get("", response_model=List[ProjectResponse])
async def list_projects(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    projects = db.query(Project).filter(Project.owner_id == current_user.id).all()
    return [
        ProjectResponse(
            id=p.id,
            name=p.name,
            description=p.description,
            created_at=p.created_at,
            updated_at=p.updated_at
        )
        for p in projects
    ]


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    project_data: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = Project(
        owner_id=current_user.id,
        name=project_data.name,
        description=project_data.description
    )
    db.add(project)
    db.commit()
    db.refresh(project)

    # Create default progression
    progression = Progression(
        project_id=project.id,
        name="Main Progression"
    )
    db.add(progression)
    db.commit()

    return ProjectResponse(
        id=project.id,
        name=project.name,
        description=project.description,
        created_at=project.created_at,
        updated_at=project.updated_at
    )


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.owner_id == current_user.id
    ).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    return ProjectResponse(
        id=project.id,
        name=project.name,
        description=project.description,
        created_at=project.created_at,
        updated_at=project.updated_at
    )


@router.patch("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: UUID,
    project_data: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.owner_id == current_user.id
    ).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    project.name = project_data.name
    if project_data.description is not None:
        project.description = project_data.description
    db.commit()
    db.refresh(project)
    return ProjectResponse(
        id=project.id,
        name=project.name,
        description=project.description,
        created_at=project.created_at,
        updated_at=project.updated_at
    )


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.owner_id == current_user.id
    ).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    db.delete(project)
    db.commit()
    return None


@router.get("/{project_id}/progression", response_model=ProgressionResponse)
async def get_progression(
    project_id: UUID,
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

    return progression


class ProgressionUpdate(BaseModel):
    key_signature: Optional[str] = None
    time_signature_numerator: Optional[int] = None
    time_signature_denominator: Optional[int] = None
    default_tempo: Optional[float] = None


@router.patch("/{project_id}/progression", response_model=ProgressionResponse)
async def update_progression(
    project_id: UUID,
    progression_data: ProgressionUpdate,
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

    if progression_data.key_signature is not None:
        progression.key_signature = progression_data.key_signature
    if progression_data.time_signature_numerator is not None:
        progression.time_signature_numerator = progression_data.time_signature_numerator
    if progression_data.time_signature_denominator is not None:
        progression.time_signature_denominator = progression_data.time_signature_denominator
    if progression_data.default_tempo is not None:
        progression.default_tempo = progression_data.default_tempo

    db.commit()
    db.refresh(progression)
    return progression


@router.get("/{project_id}/events", response_model=List[ChordEventResponse])
async def get_events(
    project_id: UUID,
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

    # Get first progression (or all if multiple)
    progression = db.query(Progression).filter(Progression.project_id == project_id).first()
    if not progression:
        return []

    events = db.query(ChordEvent).filter(
        ChordEvent.progression_id == progression.id
    ).order_by(
        ChordEvent.start_bar, ChordEvent.start_beat, ChordEvent.start_tick
    ).all()

    result = []
    for event in events:
        chord_data = {
            "id": str(event.chord.id),
            "root": event.chord.root,
            "quality": event.chord.quality,  # Now a string, not enum
            "extensions": event.chord.extensions,
            "bass_note": event.chord.bass_note,
        }
        voicing_data = None
        if event.voicing:
            voicing_data = {
                "notes": event.voicing.notes,
                "inversion": event.voicing.inversion,
            }
        result.append(ChordEventResponse(
            id=event.id,
            chord_id=event.chord_id,
            start_bar=event.start_bar,
            start_beat=event.start_beat,
            start_tick=event.start_tick,
            duration_bars=event.duration_bars,
            duration_beats=event.duration_beats,
            duration_ticks=event.duration_ticks,
            chord=chord_data,
            voicing=voicing_data
        ))
    return result


@router.put("/{project_id}/events", response_model=List[ChordEventResponse])
async def update_events(
    project_id: UUID,
    events: List[ChordEventCreate],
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

    # Delete existing events
    db.query(ChordEvent).filter(ChordEvent.progression_id == progression.id).delete()

    # Create new events
    result = []
    for event_data in events:
        # Validate and convert quality to enum
        # The validator should have normalized it, but add extra safety
        if not event_data.quality:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Chord quality is required"
            )
        
        # Normalize to lowercase string - CRITICAL: must be lowercase to match enum values
        quality_str = str(event_data.quality).lower().strip()
        
        # Validate the normalized value is in the enum
        valid_values = {q.value for q in ChordQuality}
        if quality_str not in valid_values:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Invalid chord quality '{event_data.quality}' (normalized to '{quality_str}'). Must be one of: {', '.join(sorted(valid_values))}"
            )
        
        # Create enum member from normalized value
        try:
            quality_enum = ChordQuality(quality_str)
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Failed to create enum from quality '{quality_str}': {str(e)}"
            )
        
        # Store the normalized lowercase string directly (since we're using String column now)
        # This avoids SQLAlchemy enum name/value confusion
        chord = Chord(
            root=event_data.root,
            quality=quality_str,  # Store lowercase string directly
            extensions=event_data.extensions,
            bass_note=event_data.bass_note,
            key_context=progression.key_signature
        )
        db.add(chord)
        db.flush()

        # Create chord event
        chord_event = ChordEvent(
            progression_id=progression.id,
            chord_id=chord.id,
            start_bar=event_data.start_bar,
            start_beat=event_data.start_beat,
            start_tick=event_data.start_tick,
            duration_bars=event_data.duration_bars,
            duration_beats=event_data.duration_beats,
            duration_ticks=event_data.duration_ticks
        )
        db.add(chord_event)
        db.flush()

        # Create voicing if notes provided
        if event_data.notes:
            voicing = Voicing(
                chord_event_id=chord_event.id,
                notes=event_data.notes
            )
            db.add(voicing)

        result.append(chord_event)

    db.commit()

    # Return formatted response
    formatted_result = []
    for event in result:
        db.refresh(event)
        chord_data = {
            "id": str(event.chord.id),
            "root": event.chord.root,
            "quality": event.chord.quality,  # Now a string, not enum
            "extensions": event.chord.extensions,
            "bass_note": event.chord.bass_note,
        }
        voicing_data = None
        if event.voicing:
            voicing_data = {
                "notes": event.voicing.notes,
                "inversion": event.voicing.inversion,
            }
        formatted_result.append(ChordEventResponse(
            id=event.id,
            chord_id=event.chord_id,
            start_bar=event.start_bar,
            start_beat=event.start_beat,
            start_tick=event.start_tick,
            duration_bars=event.duration_bars,
            duration_beats=event.duration_beats,
            duration_ticks=event.duration_ticks,
            chord=chord_data,
            voicing=voicing_data
        ))
    return formatted_result

