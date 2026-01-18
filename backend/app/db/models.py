from sqlalchemy import (
    Column, String, Integer, Float, ForeignKey, Boolean, Text, DateTime, ARRAY, Enum as SQLEnum
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum
from app.db.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    projects = relationship("Project", back_populates="owner", cascade="all, delete-orphan")


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    token = Column(String, unique=True, index=True, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User")


class Project(Base):
    __tablename__ = "projects"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    owner = relationship("User", back_populates="projects")
    progressions = relationship("Progression", back_populates="project", cascade="all, delete-orphan")


class Progression(Base):
    __tablename__ = "progressions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    name = Column(String, nullable=False)
    key_signature = Column(String, default="C")  # e.g., "C", "Am", "F#m"
    time_signature_numerator = Column(Integer, default=4)
    time_signature_denominator = Column(Integer, default=4)
    default_tempo = Column(Float, default=120.0)  # BPM
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    project = relationship("Project", back_populates="progressions")
    sections = relationship("Section", back_populates="progression", cascade="all, delete-orphan")
    chord_events = relationship("ChordEvent", back_populates="progression", cascade="all, delete-orphan")
    tempo_events = relationship("TempoEvent", back_populates="progression", cascade="all, delete-orphan")


class Section(Base):
    __tablename__ = "sections"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    progression_id = Column(UUID(as_uuid=True), ForeignKey("progressions.id", ondelete="CASCADE"), nullable=False)
    name = Column(String)
    start_bar = Column(Integer, nullable=False)
    end_bar = Column(Integer)
    time_signature_numerator = Column(Integer)
    time_signature_denominator = Column(Integer)
    key_signature = Column(String)

    progression = relationship("Progression", back_populates="sections")


class ChordQuality(str, enum.Enum):
    MAJ = "maj"
    MIN = "min"
    DIM = "dim"
    AUG = "aug"
    SUS2 = "sus2"
    SUS4 = "sus4"


class Chord(Base):
    __tablename__ = "chords"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    root = Column(String, nullable=False)  # "C", "C#", "Db", etc.
    # Use String with validation instead of Enum to avoid SQLAlchemy enum name/value issues
    # The enum values are stored as strings ("maj", "min", etc.)
    quality = Column(String, nullable=False)
    extensions = Column(String)  # "7", "maj7", "9", "11", "13", "b9", "#11", etc.
    bass_note = Column(String)  # For slash chords
    key_context = Column(String)  # Key for symbolic reasoning

    chord_events = relationship("ChordEvent", back_populates="chord")


class ChordEvent(Base):
    __tablename__ = "chord_events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    progression_id = Column(UUID(as_uuid=True), ForeignKey("progressions.id", ondelete="CASCADE"), nullable=False)
    chord_id = Column(UUID(as_uuid=True), ForeignKey("chords.id", ondelete="CASCADE"), nullable=False)
    start_bar = Column(Integer, nullable=False)
    start_beat = Column(Integer, default=0)
    start_tick = Column(Integer, default=0)
    duration_bars = Column(Integer, default=1)
    duration_beats = Column(Integer, default=0)
    duration_ticks = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    progression = relationship("Progression", back_populates="chord_events")
    chord = relationship("Chord", back_populates="chord_events")
    voicing = relationship("Voicing", back_populates="chord_event", uselist=False, cascade="all, delete-orphan")


class Voicing(Base):
    __tablename__ = "voicings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    chord_event_id = Column(UUID(as_uuid=True), ForeignKey("chord_events.id", ondelete="CASCADE"), unique=True, nullable=False)
    notes = Column(ARRAY(String), nullable=False)  # ["C4", "E4", "G4", "B4"]
    inversion = Column(Integer, default=0)
    spread_type = Column(String)  # "drop2", "spread", etc.

    chord_event = relationship("ChordEvent", back_populates="voicing")


class TempoEvent(Base):
    __tablename__ = "tempo_events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    progression_id = Column(UUID(as_uuid=True), ForeignKey("progressions.id", ondelete="CASCADE"), nullable=False)
    start_bar = Column(Integer, nullable=False)
    start_beat = Column(Integer, default=0)
    tempo_bpm = Column(Float, nullable=False)

    progression = relationship("Progression", back_populates="tempo_events")

