"""Create the initial donation drive schema."""

import sqlalchemy as sa

from alembic import op

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "drives",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("description", sa.String(length=2000)),
        sa.Column("organiser_name", sa.String(length=120), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint("status IN ('open', 'closed')", name="ck_drives_status"),
    )
    op.create_index("ix_drives_name", "drives", ["name"])

    op.create_table(
        "collection_points",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "drive_id",
            sa.Integer(),
            sa.ForeignKey("drives.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("address", sa.String(length=500), nullable=False),
        sa.Column("contact_details", sa.String(length=200)),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.UniqueConstraint(
            "drive_id",
            "name",
            name="uq_collection_points_drive_name",
        ),
    )

    op.create_table(
        "items",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "drive_id",
            sa.Integer(),
            sa.ForeignKey("drives.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("description", sa.String(length=1000)),
        sa.Column("target_quantity", sa.Integer(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.UniqueConstraint("drive_id", "name", name="uq_items_drive_name"),
        sa.CheckConstraint("target_quantity > 0", name="ck_items_target_positive"),
    )

    op.create_table(
        "pledges",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "drive_id",
            sa.Integer(),
            sa.ForeignKey("drives.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "item_id",
            sa.Integer(),
            sa.ForeignKey("items.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "collection_point_id",
            sa.Integer(),
            sa.ForeignKey("collection_points.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("donor_name", sa.String(length=120), nullable=False),
        sa.Column("donor_phone", sa.String(length=32), nullable=False),
        sa.Column("pledged_quantity", sa.Integer(), nullable=False),
        sa.Column(
            "received_quantity",
            sa.Integer(),
            nullable=False,
            server_default="0",
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint(
            "pledged_quantity > 0",
            name="ck_pledges_quantity_positive",
        ),
        sa.CheckConstraint(
            "received_quantity >= 0",
            name="ck_pledges_received_nonnegative",
        ),
        sa.CheckConstraint(
            "received_quantity <= pledged_quantity",
            name="ck_pledges_received_not_over_pledged",
        ),
    )
    op.create_index("ix_pledges_donor_phone", "pledges", ["donor_phone"])


def downgrade() -> None:
    op.drop_index("ix_pledges_donor_phone", table_name="pledges")
    op.drop_table("pledges")
    op.drop_table("items")
    op.drop_table("collection_points")
    op.drop_index("ix_drives_name", table_name="drives")
    op.drop_table("drives")
