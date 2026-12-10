"""Business rules for managing donation drives and their resources."""

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import CollectionPoint, Drive, Item


def create_drive(
    db: Session, *, name: str, organiser_name: str, description: str | None = None
) -> Drive:
    """Create a new open donation drive."""
    name = name.strip()
    organiser_name = organiser_name.strip()
    if not name or not organiser_name:
        raise ValueError("Drive name and organiser name are required.")
    drive = Drive(
        name=name,
        organiser_name=organiser_name,
        description=description.strip() if description else None,
        status="open",
    )
    db.add(drive)
    db.commit()
    db.refresh(drive)
    return drive


def list_drives(db: Session) -> list[Drive]:
    """Return donation drives, newest first."""
    return list(db.scalars(select(Drive).order_by(Drive.created_at.desc(), Drive.id.desc())))


def add_item(
    db: Session,
    *,
    drive_id: int,
    name: str,
    target_quantity: int,
    description: str | None = None,
) -> Item:
    """Add a needed item and target to an open drive."""
    name = name.strip()
    if not name:
        raise ValueError("Item name is required.")
    if target_quantity <= 0:
        raise ValueError("Target quantity must be greater than zero.")
    drive = db.get(Drive, drive_id)
    if drive is None:
        raise ValueError("Drive was not found.")
    if drive.status != "open":
        raise ValueError("Items can only be added to open drives.")

    existing_item = db.scalar(
        select(Item.id).where(
            Item.drive_id == drive_id,
            func.lower(Item.name) == name.lower(),
        )
    )
    if existing_item is not None:
        raise ValueError("An item with this name already exists in the drive.")
    item = Item(
        drive_id=drive_id,
        name=name,
        target_quantity=target_quantity,
        description=description.strip() if description else None,
    )
    try:
        db.add(item)
        db.commit()
        db.refresh(item)
        return item
    except IntegrityError as exc:
        db.rollback()
        raise ValueError("An item with this name already exists in the drive.") from exc


def add_collection_point(
    db: Session,
    *,
    drive_id: int,
    name: str,
    address: str,
    contact_details: str | None = None,
) -> CollectionPoint:
    """Add an active collection point to an open drive."""
    name = name.strip()
    address = address.strip()
    if not name or not address:
        raise ValueError("Collection point name and address are required.")
    drive = db.get(Drive, drive_id)
    if drive is None:
        raise ValueError("Drive was not found.")
    if drive.status != "open":
        raise ValueError("Collection points can only be added to open drives.")
    point = CollectionPoint(
        drive_id=drive_id,
        name=name,
        address=address,
        contact_details=contact_details.strip() if contact_details else None,
        is_active=True,
    )
    try:
        db.add(point)
        db.commit()
        db.refresh(point)
        return point
    except IntegrityError as exc:
        db.rollback()
        raise ValueError(
            "A collection point with this name already exists in the drive."
        ) from exc


def deactivate_collection_point(
    db: Session, *, collection_point_id: int
) -> CollectionPoint:
    """Deactivate a collection point without deleting its pledge history."""
    point = db.get(CollectionPoint, collection_point_id)
    if point is None:
        raise ValueError("Collection point was not found.")
    point.is_active = False
    db.commit()
    db.refresh(point)
    return point


def close_drive(db: Session, *, drive_id: int) -> Drive:
    """Close a drive so that no new pledges can be submitted."""
    drive = db.get(Drive, drive_id)
    if drive is None:
        raise ValueError("Drive was not found.")
    drive.status = "closed"
    db.commit()
    db.refresh(drive)
    return drive


def list_open_drives(db: Session) -> list[Drive]:
    """Return only open donation drives for the public browse page."""
    return list(
        db.scalars(
            select(Drive)
            .where(Drive.status == "open")
            .order_by(Drive.created_at.desc(), Drive.id.desc())
        )
    )


def get_drive(db: Session, *, drive_id: int) -> Drive | None:
    """Return a drive with its related items and collection points."""
    return db.get(Drive, drive_id)
