"""Private citizen follow-ups."""

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"


def upgrade():
    op.create_table(
        "observations",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "complaint_id",
            sa.Uuid(),
            sa.ForeignKey("complaints.id"),
            nullable=False,
            index=True,
        ),
        sa.Column("note", sa.String(1000), nullable=False),
        sa.Column("reference", sa.String(100)),
        sa.Column("jpeg", sa.LargeBinary()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.execute(
        """DO $$ BEGIN IF EXISTS (SELECT FROM pg_roles WHERE rolname='civic_api') THEN GRANT SELECT,INSERT ON observations TO civic_api; END IF; END $$"""
    )


def downgrade():
    op.drop_table("observations")
