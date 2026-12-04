
"""add experiences and content verification

Revision ID: 5337ab2a54a0
Revises: a65e6758cc58
Create Date: 2026-12-04 13:25:23.555468
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "5337ab2a54a0"
down_revision: Union[str, Sequence[str], None] = "a65e6758cc58"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    op.create_table(
        "experiences",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("destination_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("slug", sa.String(length=220), nullable=False),
        sa.Column("summary", sa.String(length=500), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column(
            "verification_status",
            sa.String(length=30),
            nullable=False,
        ),
        sa.Column("source_urls", sa.JSON(), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["destination_id"],
            ["destinations.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        op.f("ix_experiences_destination_id"),
        "experiences",
        ["destination_id"],
        unique=False,
    )

    op.create_index(
        op.f("ix_experiences_slug"),
        "experiences",
        ["slug"],
        unique=True,
    )

    op.add_column(
        "destinations",
        sa.Column(
            "verification_status",
            sa.String(length=30),
            server_default="pending_review",
            nullable=False,
        ),
    )

    op.add_column(
        "destinations",
        sa.Column(
            "source_urls",
            sa.JSON(),
            server_default=sa.text("'[]'::json"),
            nullable=False,
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""

    op.drop_column("destinations", "source_urls")
    op.drop_column("destinations", "verification_status")

    op.drop_index(
        op.f("ix_experiences_slug"),
        table_name="experiences",
    )

    op.drop_index(
        op.f("ix_experiences_destination_id"),
        table_name="experiences",
    )

    op.drop_table("experiences")
