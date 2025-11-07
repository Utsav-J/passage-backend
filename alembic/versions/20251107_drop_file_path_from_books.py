"""drop file_path from books

Revision ID: 20251107_drop_file_path
Revises: 
Create Date: 2025-11-07

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '20251107_drop_file_path'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Use batch operations for SQLite compatibility
    with op.batch_alter_table('books') as batch_op:
        # Drop column only if it exists; Alembic doesn't support IF EXISTS directly,
        # but batch will recreate table without the column.
        batch_op.drop_column('file_path')


def downgrade() -> None:
    with op.batch_alter_table('books') as batch_op:
        batch_op.add_column(sa.Column('file_path', sa.String(), nullable=True))


