from alembic import op
from app.api.library import Library
revision="0004_library"
down_revision="0003_live"
def upgrade():
    Library.__table__.create(op.get_bind(),checkfirst=True)
def downgrade():
    Library.__table__.drop(op.get_bind(),checkfirst=True)
