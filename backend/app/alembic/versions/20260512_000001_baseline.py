"""Baseline revision for the current SynapWork schema.

This establishes explicit Alembic lineage for environments that bootstrap
their tables via SQLModel metadata during seed. The revision is intentionally
no-op at the DDL layer and exists to make migration state machine-readable.
"""

from alembic import op


# revision identifiers, used by Alembic.
revision = "20260512_000001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
