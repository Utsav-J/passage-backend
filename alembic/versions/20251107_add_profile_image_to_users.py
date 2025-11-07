"""add profile_image_url to users

Revision ID: 20251107_add_user_profile_image
Revises: 20251107_drop_file_path
Create Date: 2025-11-07

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '20251107_add_user_profile_image'
down_revision = '20251107_drop_file_path'
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table('users') as batch_op:
        batch_op.add_column(sa.Column('profile_image_url', sa.String(), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table('users') as batch_op:
        batch_op.drop_column('profile_image_url')


