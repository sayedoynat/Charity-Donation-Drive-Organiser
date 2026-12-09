from collections.abc import Generator

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.database import Base
from app.models import CollectionPoint, Drive, Item, Pledge
from app.services.pledges import confirm_received, create_pledge, get_item_progress


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    engine = create_engine("sqlite:///:memory:")

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _record) -> None:
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    with factory() as session:
        yield session
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture()
def drive_data(db_session: Session) -> tuple[Drive, Item, CollectionPoint]:
    drive = Drive(name="Winter Drive", organiser_name="Nadia")
    item = Item(name="Coats", target_quantity=10, drive=drive)
    point = CollectionPoint(name="Main Hall", address="Cairo", drive=drive)
    db_session.add(drive)
    db_session.commit()
    return drive, item, point


def test_create_pledge_within_target(
    db_session: Session, drive_data: tuple[Drive, Item, CollectionPoint]
) -> None:
    drive, item, point = drive_data
    pledge = create_pledge(
        db_session,
        drive_id=drive.id,
        item_id=item.id,
        collection_point_id=point.id,
        donor_name=" Mona ",
        donor_phone=" 01000000000 ",
        quantity=4,
    )

    assert pledge.pledged_quantity == 4
    assert pledge.donor_name == "Mona"
    assert pledge.received_quantity == 0


def test_reject_pledge_above_remaining_target(
    db_session: Session, drive_data: tuple[Drive, Item, CollectionPoint]
) -> None:
    drive, item, point = drive_data
    create_pledge(
        db_session, drive_id=drive.id, item_id=item.id,
        collection_point_id=point.id, donor_name="Mona",
        donor_phone="01000000000", quantity=7,
    )

    with pytest.raises(ValueError, match="remaining target"):
        create_pledge(
            db_session, drive_id=drive.id, item_id=item.id,
            collection_point_id=point.id, donor_name="Ali",
            donor_phone="01000000001", quantity=4,
        )


def test_reject_pledge_for_closed_drive(
    db_session: Session, drive_data: tuple[Drive, Item, CollectionPoint]
) -> None:
    drive, item, point = drive_data
    drive.status = "closed"
    db_session.commit()

    with pytest.raises(ValueError, match="open drives"):
        create_pledge(
            db_session, drive_id=drive.id, item_id=item.id,
            collection_point_id=point.id, donor_name="Mona",
            donor_phone="01000000000", quantity=1,
        )


def test_reject_inactive_collection_point(
    db_session: Session, drive_data: tuple[Drive, Item, CollectionPoint]
) -> None:
    drive, item, point = drive_data
    point.is_active = False
    db_session.commit()

    with pytest.raises(ValueError, match="inactive"):
        create_pledge(
            db_session, drive_id=drive.id, item_id=item.id,
            collection_point_id=point.id, donor_name="Mona",
            donor_phone="01000000000", quantity=1,
        )


def test_reject_item_from_another_drive(
    db_session: Session, drive_data: tuple[Drive, Item, CollectionPoint]
) -> None:
    drive, _item, point = drive_data
    other_drive = Drive(name="Other Drive", organiser_name="Omar")
    other_item = Item(name="Books", target_quantity=5, drive=other_drive)
    db_session.add(other_drive)
    db_session.commit()

    with pytest.raises(ValueError, match="item does not belong"):
        create_pledge(
            db_session, drive_id=drive.id, item_id=other_item.id,
            collection_point_id=point.id, donor_name="Mona",
            donor_phone="01000000000", quantity=1,
        )


def test_reject_collection_point_from_another_drive(
    db_session: Session, drive_data: tuple[Drive, Item, CollectionPoint]
) -> None:
    drive, item, _point = drive_data
    other_drive = Drive(name="Other Drive", organiser_name="Omar")
    other_point = CollectionPoint(
        name="Other Hall", address="Giza", drive=other_drive
    )
    db_session.add(other_drive)
    db_session.commit()

    with pytest.raises(ValueError, match="collection point does not belong"):
        create_pledge(
            db_session, drive_id=drive.id, item_id=item.id,
            collection_point_id=other_point.id, donor_name="Mona",
            donor_phone="01000000000", quantity=1,
        )


def test_partial_and_full_receipt(
    db_session: Session, drive_data: tuple[Drive, Item, CollectionPoint]
) -> None:
    drive, item, point = drive_data
    pledge = create_pledge(
        db_session, drive_id=drive.id, item_id=item.id,
        collection_point_id=point.id, donor_name="Mona",
        donor_phone="01000000000", quantity=5,
    )

    partial = confirm_received(db_session, pledge_id=pledge.id, quantity=2)
    assert partial.received_quantity == 2
    assert partial.receipt_status == "partially_received"

    complete = confirm_received(db_session, pledge_id=pledge.id, quantity=3)
    assert complete.received_quantity == 5
    assert complete.receipt_status == "received"


def test_reject_receipt_above_outstanding_pledge(
    db_session: Session, drive_data: tuple[Drive, Item, CollectionPoint]
) -> None:
    drive, item, point = drive_data
    pledge = create_pledge(
        db_session, drive_id=drive.id, item_id=item.id,
        collection_point_id=point.id, donor_name="Mona",
        donor_phone="01000000000", quantity=3,
    )

    with pytest.raises(ValueError, match="outstanding pledge"):
        confirm_received(db_session, pledge_id=pledge.id, quantity=4)


def test_progress_counts_received_not_pledged(
    db_session: Session, drive_data: tuple[Drive, Item, CollectionPoint]
) -> None:
    drive, item, point = drive_data
    pledge = create_pledge(
        db_session, drive_id=drive.id, item_id=item.id,
        collection_point_id=point.id, donor_name="Mona",
        donor_phone="01000000000", quantity=6,
    )
    confirm_received(db_session, pledge_id=pledge.id, quantity=2)

    progress = get_item_progress(db_session, item_id=item.id)
    assert progress == {
        "target_quantity": 10,
        "received_quantity": 2,
        "remaining_quantity": 8,
        "progress_percentage": 20.0,
    }
