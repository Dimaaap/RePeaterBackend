"""merge migration heads

Revision ID: 1527475e8724
Revises: 6bcf5da7ea95, cb9da742dbbc
Create Date: 2026-12-14 19:18:51.003031

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '1527475e8724'
down_revision: Union[str, Sequence[str], None] = ('6bcf5da7ea95', 'cb9da742dbbc')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
