"""Add server-supplied feedback for observed plays."""
from alembic import op
import sqlalchemy as sa

revision = "0002_feedback"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade():
    if not sa.inspect(op.get_bind()).has_table("interaction_feedback"):
        op.create_table("interaction_feedback",
            sa.Column("interaction_id", sa.Integer(), sa.ForeignKey("interactions.id", ondelete="CASCADE"), primary_key=True),
            sa.Column("effective_view_flag", sa.Boolean(), nullable=False),
            sa.Column("long_view_flag", sa.Boolean(), nullable=False))


def downgrade():
    op.drop_table("interaction_feedback")
