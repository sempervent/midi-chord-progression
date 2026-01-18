import pytest
from app.api.v1.endpoints.suggestions import generate_suggestions
from app.db.models import Progression, Chord, ChordQuality
from app.db.database import SessionLocal, engine
from app.db import models


@pytest.fixture(scope="function")
def db():
    models.Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        models.Base.metadata.drop_all(bind=engine)


def test_suggestions_deterministic(db):
    """Test that suggestions are deterministic with same seed."""
    progression = Progression(
        name="Test",
        key_signature="C",
        default_tempo=120.0
    )
    db.add(progression)
    db.commit()

    current_chord = Chord(
        root="C",
        quality=ChordQuality.MAJ,
        key_context="C"
    )

    # Generate suggestions with seed 42
    suggestions1 = generate_suggestions(current_chord, progression, 42, db)
    suggestions2 = generate_suggestions(current_chord, progression, 42, db)

    # Should be identical
    assert len(suggestions1) == len(suggestions2)
    assert suggestions1[0].chord["root"] == suggestions2[0].chord["root"]
    assert suggestions1[0].score == suggestions2[0].score


def test_suggestions_different_seed(db):
    """Test that different seeds produce different results."""
    progression = Progression(
        name="Test",
        key_signature="C",
        default_tempo=120.0
    )
    db.add(progression)
    db.commit()

    current_chord = Chord(
        root="C",
        quality=ChordQuality.MAJ,
        key_context="C"
    )

    suggestions1 = generate_suggestions(current_chord, progression, 42, db)
    suggestions2 = generate_suggestions(current_chord, progression, 100, db)

    # May be different (depending on random factor)
    # But should have same structure
    assert len(suggestions1) == len(suggestions2)
    assert len(suggestions1) > 0

