"""Initial migration

Revision ID: 001_initial
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('email', sa.String(), nullable=False),
        sa.Column('username', sa.String(), nullable=False),
        sa.Column('hashed_password', sa.String(), nullable=False),
        sa.Column('is_active', sa.Boolean(), default=True),
        sa.Column('is_superuser', sa.Boolean(), default=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index('ix_users_email', 'users', ['email'], unique=True)
    op.create_index('ix_users_username', 'users', ['username'], unique=True)

    # Create refresh_tokens table
    op.create_table(
        'refresh_tokens',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('token', sa.String(), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    )
    op.create_index('ix_refresh_tokens_token', 'refresh_tokens', ['token'], unique=True)

    # Create projects table
    op.create_table(
        'projects',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('owner_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('description', sa.Text()),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['owner_id'], ['users.id'], ondelete='CASCADE'),
    )
    op.create_index('ix_projects_owner_id', 'projects', ['owner_id'])

    # Create progressions table
    op.create_table(
        'progressions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('project_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('key_signature', sa.String(), default='C'),
        sa.Column('time_signature_numerator', sa.Integer(), default=4),
        sa.Column('time_signature_denominator', sa.Integer(), default=4),
        sa.Column('default_tempo', sa.Float(), default=120.0),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ondelete='CASCADE'),
    )
    op.create_index('ix_progressions_project_id', 'progressions', ['project_id'])

    # Create sections table
    op.create_table(
        'sections',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('progression_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String()),
        sa.Column('start_bar', sa.Integer(), nullable=False),
        sa.Column('end_bar', sa.Integer()),
        sa.Column('time_signature_numerator', sa.Integer()),
        sa.Column('time_signature_denominator', sa.Integer()),
        sa.Column('key_signature', sa.String()),
        sa.ForeignKeyConstraint(['progression_id'], ['progressions.id'], ondelete='CASCADE'),
    )

    # Create chords table
    op.create_table(
        'chords',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('root', sa.String(), nullable=False),
        sa.Column('quality', sa.Enum('maj', 'min', 'dim', 'aug', 'sus2', 'sus4', name='chordquality'), nullable=False),
        sa.Column('extensions', sa.String()),
        sa.Column('bass_note', sa.String()),
        sa.Column('key_context', sa.String()),
    )

    # Create chord_events table
    op.create_table(
        'chord_events',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('progression_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('chord_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('start_bar', sa.Integer(), nullable=False),
        sa.Column('start_beat', sa.Integer(), default=0),
        sa.Column('start_tick', sa.Integer(), default=0),
        sa.Column('duration_bars', sa.Integer(), default=1),
        sa.Column('duration_beats', sa.Integer(), default=0),
        sa.Column('duration_ticks', sa.Integer(), default=0),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['progression_id'], ['progressions.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['chord_id'], ['chords.id'], ondelete='CASCADE'),
    )
    op.create_index('ix_chord_events_progression_id', 'chord_events', ['progression_id'])
    op.create_index('ix_chord_events_start', 'chord_events', ['progression_id', 'start_bar', 'start_beat', 'start_tick'])

    # Create voicings table
    op.create_table(
        'voicings',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('chord_event_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('notes', postgresql.ARRAY(sa.String()), nullable=False),
        sa.Column('inversion', sa.Integer(), default=0),
        sa.Column('spread_type', sa.String()),
        sa.ForeignKeyConstraint(['chord_event_id'], ['chord_events.id'], ondelete='CASCADE'),
    )
    op.create_index('ix_voicings_chord_event_id', 'voicings', ['chord_event_id'], unique=True)

    # Create tempo_events table
    op.create_table(
        'tempo_events',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('progression_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('start_bar', sa.Integer(), nullable=False),
        sa.Column('start_beat', sa.Integer(), default=0),
        sa.Column('tempo_bpm', sa.Float(), nullable=False),
        sa.ForeignKeyConstraint(['progression_id'], ['progressions.id'], ondelete='CASCADE'),
    )
    op.create_index('ix_tempo_events_progression_id', 'tempo_events', ['progression_id'])


def downgrade() -> None:
    op.drop_index('ix_tempo_events_progression_id', 'tempo_events')
    op.drop_table('tempo_events')
    op.drop_index('ix_voicings_chord_event_id', 'voicings')
    op.drop_table('voicings')
    op.drop_index('ix_chord_events_start', 'chord_events')
    op.drop_index('ix_chord_events_progression_id', 'chord_events')
    op.drop_table('chord_events')
    op.drop_table('chords')
    op.drop_table('sections')
    op.drop_index('ix_progressions_project_id', 'progressions')
    op.drop_table('progressions')
    op.drop_index('ix_projects_owner_id', 'projects')
    op.drop_table('projects')
    op.drop_index('ix_refresh_tokens_token', 'refresh_tokens')
    op.drop_table('refresh_tokens')
    op.drop_index('ix_users_username', 'users')
    op.drop_index('ix_users_email', 'users')
    op.drop_table('users')
    op.execute('DROP TYPE IF EXISTS chordquality')

