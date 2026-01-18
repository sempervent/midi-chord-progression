"""add chordquality enum values

Revision ID: 002_add_chordquality_values
Revises: 001_initial
Create Date: 2026-01-04
"""

from alembic import op

# revision identifiers, used by Alembic.
revision = "002_add_chordquality_values"
down_revision = "001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # This migration is a no-op since we're converting to String in migration 003
    # The enum values already exist from migration 001, and migration 003 will
    # convert the column to VARCHAR anyway, so we don't need to add enum values here.
    # This migration exists for migration chain continuity.
    pass


def downgrade() -> None:
    # Postgres cannot remove enum values easily.
    # Intentionally left as a no-op.
    pass

