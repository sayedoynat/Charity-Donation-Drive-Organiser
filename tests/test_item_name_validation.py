from collections.abc import Generator

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.database import Base
from app.models import Drive
from app.services.drives import add_item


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


def test_item_names_are_unique_case_insensitively(db_session: Session) -> None:
    drive = Drive(name="Winter Support", organiser_name="Sayed")
    db_session.add(drive)
    db_session.commit()

    add_item(
        db_session,
        drive_id=drive.id,
        name="Winter Clothes",
        target_quantity=50,
    )

    with pytest.raises(ValueError, match="already exists"):
        add_item(
            db_session,
            drive_id=drive.id,
            name="winter clothes",
            target_quantity=20,
        )
