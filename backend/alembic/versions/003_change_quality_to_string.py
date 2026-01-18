"""change quality column from enum to string

Revision ID: 003_change_quality_to_string
Revises: 002_add_chordquality_values
Create Date: 2026-01-04
"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "003_change_quality_to_string"
down_revision = "002_add_chordquality_values"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Change quality column from enum to string
    # First, alter the column to text (this will convert enum values to strings)
    op.execute("""
        ALTER TABLE chords 
        ALTER COLUMN quality TYPE VARCHAR USING quality::text;
    """)
    
    # Drop the enum type (optional, but cleans up)
    op.execute("DROP TYPE IF EXISTS chordquality")


def downgrade() -> None:
    # Recreate enum type
    op.execute("""
        CREATE TYPE chordquality AS ENUM ('maj', 'min', 'dim', 'aug', 'sus2', 'sus4');
    """)
    
    # Convert back to enum (will fail if any invalid values exist)
    op.execute("""
        ALTER TABLE chords 
        ALTER COLUMN quality TYPE chordquality USING quality::chordquality;
    """)

