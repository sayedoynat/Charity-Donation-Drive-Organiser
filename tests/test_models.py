from collections.abc import Generator

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from app.database import Base, get_db
from app.models import CollectionPoint, Drive, Item, Pledge


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    test_engine = create_engine("sqlite:///:memory:")

    @event.listens_for(test_engine, "connect")
    def enable_foreign_keys(connection, _record) -> None:
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(test_engine)
    testing_session = sessionmaker(bind=test_engine, expire_on_commit=False)
    with testing_session() as session:
        yield session
    Base.metadata.drop_all(test_engine)
    test_engine.dispose()


def make_drive_with_item_and_point(db_session: Session) -> tuple[Drive, Item, CollectionPoint]:
    drive = Drive(name="Winter Drive", organiser_name="Nadia")
    item = Item(name="Coats", target_quantity=10, drive=drive)
    point = CollectionPoint(name="Main Hall", address="Cairo", drive=drive)
    db_session.add(drive)
    db_session.flush()
    return drive, item, point


def test_drive_item_point_and_pledge_relationships(db_session: Session) -> None:
    drive, item, point = make_drive_with_item_and_point(db_session)
    pledge = Pledge(
        drive=drive,
        item=item,
        collection_point=point,
        donor_name="Mona",
        donor_phone="01000000000",
        pledged_quantity=4,
    )
    db_session.add(pledge)
    db_session.commit()

    assert drive.items == [item]
    assert drive.collection_points == [point]
    assert drive.pledges == [pledge]
    assert pledge.remaining_quantity == 4
    assert pledge.receipt_status == "pending"


def test_partial_and_full_receipt_statuses(db_session: Session) -> None:
    drive, item, point = make_drive_with_item_and_point(db_session)
    pledge = Pledge(
        drive=drive,
        item=item,
        collection_point=point,
        donor_name="Mona",
        donor_phone="01000000000",
        pledged_quantity=4,
        received_quantity=2,
    )

    assert pledge.remaining_quantity == 2
    assert pledge.receipt_status == "partially_received"

    pledge.received_quantity = 4
    assert pledge.remaining_quantity == 0
    assert pledge.receipt_status == "received"


def test_database_rejects_non_positive_target(db_session: Session) -> None:
    drive = Drive(name="Invalid Drive", organiser_name="Nadia")
    db_session.add(drive)
    db_session.flush()
    db_session.add(Item(name="Books", target_quantity=0, drive=drive))

    with pytest.raises(IntegrityError):
        db_session.flush()


def test_database_rejects_received_quantity_above_pledge(db_session: Session) -> None:
    drive, item, point = make_drive_with_item_and_point(db_session)
    pledge = Pledge(
        drive=drive,
        item=item,
        collection_point=point,
        donor_name="Mona",
        donor_phone="01000000000",
        pledged_quantity=2,
        received_quantity=3,
    )
    db_session.add(pledge)

    with pytest.raises(IntegrityError):
        db_session.flush()


def test_get_db_yields_and_closes_session(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeSession:
        closed = False

        def close(self) -> None:
            self.closed = True

    fake_session = FakeSession()
    monkeypatch.setattr("app.database.SessionLocal", lambda: fake_session)

    generator = get_db()
    assert next(generator) is fake_session
    with pytest.raises(StopIteration):
        next(generator)
    assert fake_session.closed is True
