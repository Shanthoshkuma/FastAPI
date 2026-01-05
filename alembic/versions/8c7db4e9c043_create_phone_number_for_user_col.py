"""create phone number for user col

Revision ID: 8c7db4e9c043
Revises: 
Create Date: 2025-12-24 05:26:18.392390

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import models

# revision identifiers, used by Alembic.
revision: str = '8c7db4e9c043'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('users',sa.Column('phone_number', sa.String(), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('users', 'phone_number')
