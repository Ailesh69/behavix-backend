"""make events.button_id a string (05828d8eb992 was empty)

Revision ID: a1b2c3d4e5f6
Revises: 05828d8eb992
"""
from alembic import op
import sqlalchemy as sa

revision = "a1b2c3d4e5f6"
down_revision = "05828d8eb992"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column("events", "button_id", type_=sa.String(), existing_type=sa.Integer(),
                    existing_nullable=True, postgresql_using="button_id::text")


def downgrade() -> None:
    op.alter_column("events", "button_id", type_=sa.Integer(), existing_type=sa.String(),
                    existing_nullable=True, postgresql_using="button_id::integer")
