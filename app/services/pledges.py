"""Business rules for donation pledges and receipt tracking."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import CollectionPoint, Drive, Item, Pledge


def create_pledge(
    db: Session,
    *,
    drive_id: int,
    item_id: int,
    collection_point_id: int,
    donor_name: str,
    donor_phone: str,
    quantity: int,
) -> Pledge:
    """Create a pledge while enforcing drive, point, and target rules.

    PostgreSQL serializes pledges for the same item by locking its row before
    calculating the already-pledged quantity.
    """
    try:
        if quantity <= 0:
            raise ValueError("Pledge quantity must be greater than zero.")
        donor_name = donor_name.strip()
        donor_phone = donor_phone.strip()
        if not donor_name or not donor_phone:
            raise ValueError("Donor name and phone number are required.")

        item = db.scalar(
            select(Item).where(Item.id == item_id).with_for_update()
        )
        if item is None or item.drive_id != drive_id:
            raise ValueError("The selected item does not belong to this drive.")

        drive = db.get(Drive, drive_id)
        if drive is None or drive.status != "open":
            raise ValueError("Pledges can only be submitted to open drives.")

        point = db.get(CollectionPoint, collection_point_id)
        if point is None or point.drive_id != drive_id:
            raise ValueError("The collection point does not belong to this drive.")
        if not point.is_active:
            raise ValueError("The selected collection point is inactive.")

        pledged = db.scalar(
            select(func.coalesce(func.sum(Pledge.pledged_quantity), 0)).where(
                Pledge.item_id == item_id
            )
        )
        if pledged + quantity > item.target_quantity:
            remaining = item.target_quantity - pledged
            raise ValueError(
                f"Requested quantity exceeds the remaining target ({remaining})."
            )

        pledge = Pledge(
            drive_id=drive_id,
            item_id=item_id,
            collection_point_id=collection_point_id,
            donor_name=donor_name,
            donor_phone=donor_phone,
            pledged_quantity=quantity,
            received_quantity=0,
        )
        db.add(pledge)
        db.commit()
        db.refresh(pledge)
        return pledge
    except Exception:
        db.rollback()
        raise


def confirm_received(
    db: Session, *, pledge_id: int, quantity: int
) -> Pledge:
    """Record a full or partial receipt against an existing pledge."""
    try:
        if quantity <= 0:
            raise ValueError("Received quantity must be greater than zero.")

        pledge = db.scalar(
            select(Pledge).where(Pledge.id == pledge_id).with_for_update()
        )
        if pledge is None:
            raise ValueError("Pledge was not found.")

        if quantity > pledge.remaining_quantity:
            raise ValueError(
                f"Received quantity exceeds the outstanding pledge "
                f"({pledge.remaining_quantity})."
            )

        pledge.received_quantity += quantity
        db.commit()
        db.refresh(pledge)
        return pledge
    except Exception:
        db.rollback()
        raise


def get_item_progress(db: Session, *, item_id: int) -> dict[str, int | float]:
    """Return progress based on received items, never pledged quantities."""
    item = db.get(Item, item_id)
    if item is None:
        raise ValueError("Item was not found.")

    received = db.scalar(
        select(func.coalesce(func.sum(Pledge.received_quantity), 0)).where(
            Pledge.item_id == item_id
        )
    )
    return {
        "target_quantity": item.target_quantity,
        "received_quantity": received,
        "remaining_quantity": max(item.target_quantity - received, 0),
        "progress_percentage": min(received / item.target_quantity * 100, 100.0),
    }
