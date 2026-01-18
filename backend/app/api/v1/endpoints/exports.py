from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.orm import Session
from uuid import UUID
import io
import tempfile
import os
from app.db.database import get_db
from app.db.models import User, Project, Progression, ChordEvent, Chord, Voicing, TempoEvent
from app.core.dependencies import get_current_user
from app.services.midi_export import generate_midi
from app.services.pdf_export import generate_sheet_pdf, generate_tab_pdf

router = APIRouter()


@router.get("/{project_id}/export/midi")
async def export_midi(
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

    # Generate MIDI
    midi_bytes = generate_midi(progression, db)

    return StreamingResponse(
        io.BytesIO(midi_bytes),
        media_type="audio/midi",
        headers={
            "Content-Disposition": f'attachment; filename="{project.name}.mid"'
        }
    )


@router.get("/{project_id}/export/sheet.pdf")
async def export_sheet_pdf(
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

    # Generate PDF
    pdf_bytes = generate_sheet_pdf(progression, db)

    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'inline; filename="{project.name}_sheet.pdf"'
        }
    )


@router.get("/{project_id}/export/tab.pdf")
async def export_tab_pdf(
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

    # Generate PDF
    pdf_bytes = generate_tab_pdf(progression, db)

    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'inline; filename="{project.name}_tab.pdf"'
        }
    )

