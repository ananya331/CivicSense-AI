"""Human links, idle expiration and admin factor replay guard."""

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"


def upgrade():
    op.add_column("accounts", sa.Column("last_factor", sa.Integer()))
    op.add_column(
        "sessions",
        sa.Column(
            "activity",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.add_column(
        "sessions",
        sa.Column(
            "second_factor", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
    )
    op.create_table(
        "review_links",
        sa.Column(
            "source", sa.Uuid(), sa.ForeignKey("complaints.id"), primary_key=True
        ),
        sa.Column("target", sa.Uuid(), sa.ForeignKey("complaints.id"), nullable=False),
        sa.Column("reviewer", sa.Uuid(), sa.ForeignKey("accounts.id"), nullable=False),
        sa.Column("reason", sa.String(300), nullable=False),
    )
    op.execute("""DO $$ BEGIN IF EXISTS (SELECT FROM pg_roles WHERE rolname='civic_api') THEN
 GRANT UPDATE(last_factor) ON accounts TO civic_api;
 GRANT UPDATE(activity) ON sessions TO civic_api;
 GRANT SELECT,INSERT,DELETE ON review_links TO civic_api;
 END IF; END $$""")


def downgrade():
    op.drop_table("review_links")
    op.drop_column("sessions", "activity")
    op.drop_column("sessions", "second_factor")
    op.drop_column("accounts", "last_factor")
