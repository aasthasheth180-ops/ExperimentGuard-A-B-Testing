"""add workspace ownership foundation

Revision ID: ee3de4760b55
Revises: 0081bdacd709
Create Date: 2026-11-17 14:57:48.632993

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ee3de4760b55'
down_revision: Union[str, Sequence[str], None] = '0081bdacd709'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add workspace ownership without modifying existing experiment data."""

    # 1. Create the workspaces table.
    op.create_table(
        "workspaces",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
        ),
    )

    # 2. Create the workspace memberships table.
    op.create_table(
        "workspace_memberships",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column(
            "workspace_id",
            sa.Integer(),
            sa.ForeignKey("workspaces.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("platform_users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("role", sa.String(length=20), nullable=False),
        sa.UniqueConstraint(
            "workspace_id",
            "user_id",
            name="uq_workspace_membership_user",
        ),
        sa.CheckConstraint(
            "role IN ('owner', 'admin', 'member', 'viewer')",
            name="ck_workspace_membership_role",
        ),
    )

    op.create_index(
        "ix_workspace_memberships_workspace_id",
        "workspace_memberships",
        ["workspace_id"],
    )

    op.create_index(
        "ix_workspace_memberships_user_id",
        "workspace_memberships",
        ["user_id"],
    )

    # 3. Add nullable ownership columns to existing experiments.
    op.add_column(
        "experiments",
        sa.Column("workspace_id", sa.Integer(), nullable=True),
    )

    op.add_column(
        "experiments",
        sa.Column("created_by_user_id", sa.Integer(), nullable=True),
    )

    op.create_foreign_key(
        "fk_experiments_workspace_id",
        "experiments",
        "workspaces",
        ["workspace_id"],
        ["id"],
    )

    op.create_foreign_key(
        "fk_experiments_created_by_user_id",
        "experiments",
        "platform_users",
        ["created_by_user_id"],
        ["id"],
        ondelete="SET NULL",
    )

    op.create_index(
        "ix_experiments_workspace_id",
        "experiments",
        ["workspace_id"],
    )


def downgrade() -> None:
    """Remove workspace ownership schema."""

    op.drop_index(
        "ix_experiments_workspace_id",
        table_name="experiments",
    )

    op.drop_constraint(
        "fk_experiments_created_by_user_id",
        "experiments",
        type_="foreignkey",
    )

    op.drop_constraint(
        "fk_experiments_workspace_id",
        "experiments",
        type_="foreignkey",
    )

    op.drop_column("experiments", "created_by_user_id")
    op.drop_column("experiments", "workspace_id")

    op.drop_index(
        "ix_workspace_memberships_user_id",
        table_name="workspace_memberships",
    )

    op.drop_index(
        "ix_workspace_memberships_workspace_id",
        table_name="workspace_memberships",
    )

    op.drop_table("workspace_memberships")
    op.drop_table("workspaces")
