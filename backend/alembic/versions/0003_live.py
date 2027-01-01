"""Live-only indexing tables. No migration of prior demo events."""
from alembic import op
from app.models.catalog import Asset,Totals,Seen,Pair,Revision,Provenance

revision="0003_live"
down_revision="0002_feedback"
branch_labels=None
depends_on=None
models=(Asset,Totals,Seen,Pair,Revision,Provenance)

def upgrade():
    for model in models:
        model.__table__.create(op.get_bind(),checkfirst=True)

def downgrade():
    for model in reversed(models):
        model.__table__.drop(op.get_bind(),checkfirst=True)
