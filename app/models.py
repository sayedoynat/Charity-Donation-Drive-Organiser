from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Drive(Base):
    __tablename__ = "drives"
    __table_args__ = (
        CheckConstraint("status IN ('open', 'closed')", name="ck_drives_status"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(String(2000))
    organiser_name: Mapped[str] = mapped_column(String(120), nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="open")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    items: Mapped[list[Item]] = relationship(
        back_populates="drive",
        cascade="all, delete-orphan",
    )
    collection_points: Mapped[list[CollectionPoint]] = relationship(
        back_populates="drive",
        cascade="all, delete-orphan",
    )
    pledges: Mapped[list[Pledge]] = relationship(back_populates="drive")


class Item(Base):
    __tablename__ = "items"
    __table_args__ = (
        UniqueConstraint("drive_id", "name", name="uq_items_drive_name"),
        CheckConstraint("target_quantity > 0", name="ck_items_target_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    drive_id: Mapped[int] = mapped_column(
        ForeignKey("drives.id", ondelete="CASCADE"),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(1000))
    target_quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    drive: Mapped[Drive] = relationship(back_populates="items")
    pledges: Mapped[list[Pledge]] = relationship(back_populates="item")


class CollectionPoint(Base):
    __tablename__ = "collection_points"
    __table_args__ = (
        UniqueConstraint(
            "drive_id",
            "name",
            name="uq_collection_points_drive_name",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    drive_id: Mapped[int] = mapped_column(
        ForeignKey("drives.id", ondelete="CASCADE"),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    address: Mapped[str] = mapped_column(String(500), nullable=False)
    contact_details: Mapped[Optional[str]] = mapped_column(String(200))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    drive: Mapped[Drive] = relationship(back_populates="collection_points")
    pledges: Mapped[list[Pledge]] = relationship(back_populates="collection_point")


class Pledge(Base):
    __tablename__ = "pledges"
    __table_args__ = (
        CheckConstraint("pledged_quantity > 0", name="ck_pledges_quantity_positive"),
        CheckConstraint("received_quantity >= 0", name="ck_pledges_received_nonnegative"),
        CheckConstraint(
            "received_quantity <= pledged_quantity",
            name="ck_pledges_received_not_over_pledged",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    drive_id: Mapped[int] = mapped_column(
        ForeignKey("drives.id", ondelete="RESTRICT"),
        nullable=False,
    )
    item_id: Mapped[int] = mapped_column(
        ForeignKey("items.id", ondelete="RESTRICT"),
        nullable=False,
    )
    collection_point_id: Mapped[int] = mapped_column(
        ForeignKey("collection_points.id", ondelete="RESTRICT"),
        nullable=False,
    )
    donor_name: Mapped[str] = mapped_column(String(120), nullable=False)
    donor_phone: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    pledged_quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    received_quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    drive: Mapped[Drive] = relationship(back_populates="pledges")
    item: Mapped[Item] = relationship(back_populates="pledges")
    collection_point: Mapped[CollectionPoint] = relationship(back_populates="pledges")

    @property
    def remaining_quantity(self) -> int:
        return self.pledged_quantity - self.received_quantity

    @property
    def receipt_status(self) -> str:
        if self.received_quantity == 0:
            return "pending"
        if self.received_quantity < self.pledged_quantity:
            return "partially_received"
        return "received"
