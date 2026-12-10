from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import CollectionPoint, Drive, Item


@pytest.fixture()
def api_context() -> Generator[
    tuple[TestClient, Session, Drive, Item, CollectionPoint], None, None
]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _record) -> None:
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    db = factory()
    drive = Drive(name="Winter Drive", organiser_name="Nadia")
    item = Item(name="Coats", target_quantity=10, drive=drive)
    point = CollectionPoint(name="Main Hall", address="Cairo", drive=drive)
    db.add(drive)
    db.commit()

    def override_get_db() -> Generator[Session, None, None]:
        yield db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client, db, drive, item, point

    app.dependency_overrides.clear()
    db.close()
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_submit_pledge_returns_created_resource(api_context) -> None:
    client, _db, drive, item, point = api_context
    response = client.post(
        f"/drives/{drive.id}/pledges",
        json={
            "drive_id": drive.id,
            "item_id": item.id,
            "collection_point_id": point.id,
            "donor_name": "Mona",
            "donor_phone": "01000000000",
            "quantity": 3,
        },
    )

    assert response.status_code == 201
    assert response.json()["pledged_quantity"] == 3
    assert response.json()["receipt_status"] == "pending"
    assert response.json()["remaining_quantity"] == 3


def test_submit_pledge_rejects_exceeding_target(api_context) -> None:
    client, _db, drive, item, point = api_context
    payload = {
        "drive_id": drive.id,
        "item_id": item.id,
        "collection_point_id": point.id,
        "donor_name": "Mona",
        "donor_phone": "01000000000",
        "quantity": 11,
    }

    response = client.post(f"/drives/{drive.id}/pledges", json=payload)

    assert response.status_code == 400
    assert "remaining target" in response.json()["detail"]


def test_receive_items_and_read_progress(api_context) -> None:
    client, _db, drive, item, point = api_context
    created = client.post(
        f"/drives/{drive.id}/pledges",
        json={
            "drive_id": drive.id,
            "item_id": item.id,
            "collection_point_id": point.id,
            "donor_name": "Mona",
            "donor_phone": "01000000000",
            "quantity": 5,
        },
    )
    pledge_id = created.json()["id"]

    received = client.post(
        f"/pledges/{pledge_id}/receive",
        json={"quantity": 2},
    )
    progress = client.get(f"/items/{item.id}/progress")

    assert received.status_code == 200
    assert received.json()["receipt_status"] == "partially_received"
    assert progress.status_code == 200
    assert progress.json() == {
        "target_quantity": 10,
        "received_quantity": 2,
        "remaining_quantity": 8,
        "progress_percentage": 20.0,
    }


def test_receive_unknown_pledge_returns_404(api_context) -> None:
    client, _db, _drive, _item, _point = api_context

    response = client.post("/pledges/999/receive", json={"quantity": 1})

    assert response.status_code == 404


def test_unknown_item_progress_returns_404(api_context) -> None:
    client, _db, _drive, _item, _point = api_context

    response = client.get("/items/999/progress")

    assert response.status_code == 404


def test_pledge_url_and_body_drive_ids_must_match(api_context) -> None:
    client, _db, drive, item, point = api_context

    response = client.post(
        f"/drives/{drive.id}/pledges",
        json={
            "drive_id": drive.id + 1,
            "item_id": item.id,
            "collection_point_id": point.id,
            "donor_name": "Mona",
            "donor_phone": "01000000000",
            "quantity": 1,
        },
    )

    assert response.status_code == 400


def test_pending_pledges_include_all_points_and_exclude_received(api_context) -> None:
    client, db, drive, item, point = api_context
    second_point = CollectionPoint(
        name="Community Center",
        address="Giza",
        drive_id=drive.id,
    )
    db.add(second_point)
    db.commit()

    first = client.post(
        f"/drives/{drive.id}/pledges",
        json={
            "drive_id": drive.id,
            "item_id": item.id,
            "collection_point_id": point.id,
            "donor_name": "Mona",
            "donor_phone": "01000000000",
            "quantity": 2,
        },
    ).json()
    second = client.post(
        f"/drives/{drive.id}/pledges",
        json={
            "drive_id": drive.id,
            "item_id": item.id,
            "collection_point_id": second_point.id,
            "donor_name": "Omar",
            "donor_phone": "01000000001",
            "quantity": 3,
        },
    ).json()
    client.post(f"/pledges/{second['id']}/receive", json={"quantity": 3})

    response = client.get(f"/drives/{drive.id}/pending-pledges")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == first["id"]
    assert response.json()[0]["collection_point_name"] == "Main Hall"
    assert response.json()[0]["remaining_quantity"] == 2


def test_pending_pledges_can_be_filtered_by_collection_point(api_context) -> None:
    client, db, drive, item, point = api_context
    second_point = CollectionPoint(
        name="Community Center",
        address="Giza",
        drive_id=drive.id,
    )
    db.add(second_point)
    db.commit()

    client.post(
        f"/drives/{drive.id}/pledges",
        json={
            "drive_id": drive.id,
            "item_id": item.id,
            "collection_point_id": point.id,
            "donor_name": "Mona",
            "donor_phone": "01000000000",
            "quantity": 2,
        },
    )
    client.post(
        f"/drives/{drive.id}/pledges",
        json={
            "drive_id": drive.id,
            "item_id": item.id,
            "collection_point_id": second_point.id,
            "donor_name": "Omar",
            "donor_phone": "01000000001",
            "quantity": 3,
        },
    )

    response = client.get(
        f"/drives/{drive.id}/pending-pledges",
        params={"collection_point_id": second_point.id},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["donor_name"] == "Omar"


def test_pending_pledges_returns_404_for_unknown_drive(api_context) -> None:
    client, _db, _drive, _item, _point = api_context

    response = client.get("/drives/999/pending-pledges")

    assert response.status_code == 404


def test_pending_pledges_html_page_shows_drive_wide_pledges(api_context) -> None:
    client, db, drive, item, point = api_context
    second_point = CollectionPoint(
        name="Community Center",
        address="Giza",
        drive_id=drive.id,
    )
    db.add(second_point)
    db.commit()

    for donor, phone, collection_point_id, quantity in [
        ("Mona", "01000000000", point.id, 2),
        ("Omar", "01000000001", second_point.id, 3),
    ]:
        client.post(
            f"/drives/{drive.id}/pledges",
            json={
                "drive_id": drive.id,
                "item_id": item.id,
                "collection_point_id": collection_point_id,
                "donor_name": donor,
                "donor_phone": phone,
                "quantity": quantity,
            },
        )

    response = client.get(f"/drives/{drive.id}/pending-pledges/view")

    assert response.status_code == 200
    assert "Pending pledges" in response.text
    assert "Mona" in response.text
    assert "Omar" in response.text
    assert "Main Hall" in response.text
    assert "Community Center" in response.text
    assert "All collection points" in response.text


def test_pending_pledges_html_page_shows_empty_state(api_context) -> None:
    client, _db, drive, _item, _point = api_context

    response = client.get(f"/drives/{drive.id}/pending-pledges/view")

    assert response.status_code == 200
    assert "No pending pledges" in response.text


def test_pending_pledges_html_page_returns_404_for_unknown_drive(api_context) -> None:
    client, _db, _drive, _item, _point = api_context

    response = client.get("/drives/999/pending-pledges/view")

    assert response.status_code == 404


def test_create_and_list_donation_drives(api_context) -> None:
    client, _db, _drive, _item, _point = api_context

    created = client.post(
        "/drives",
        json={
            "name": "Ramadan Drive",
            "organiser_name": "Sara",
            "description": "Winter clothing collection",
        },
    )

    assert created.status_code == 201
    assert created.json()["name"] == "Ramadan Drive"
    assert created.json()["status"] == "open"

    listed = client.get("/drives")
    assert listed.status_code == 200
    assert any(drive["name"] == "Ramadan Drive" for drive in listed.json())


def test_add_item_to_drive_and_reject_duplicate_name(api_context) -> None:
    client, _db, drive, _item, _point = api_context
    payload = {
        "name": "Blankets",
        "description": "New blankets",
        "target_quantity": 25,
    }

    created = client.post(f"/drives/{drive.id}/items", json=payload)
    duplicate = client.post(f"/drives/{drive.id}/items", json=payload)

    assert created.status_code == 201
    assert created.json()["target_quantity"] == 25
    assert duplicate.status_code == 400


def test_add_collection_point_to_drive(api_context) -> None:
    client, _db, drive, _item, _point = api_context

    response = client.post(
        f"/drives/{drive.id}/collection-points",
        json={
            "name": "School Hall",
            "address": "Nasr City, Cairo",
            "contact_details": "01000000000",
        },
    )

    assert response.status_code == 201
    assert response.json()["name"] == "School Hall"
    assert response.json()["is_active"] is True


def test_closed_drive_rejects_new_items_and_pledges(api_context) -> None:
    client, _db, drive, item, point = api_context
    closed = client.post(f"/drives/{drive.id}/close")
    item_response = client.post(
        f"/drives/{drive.id}/items",
        json={"name": "Shoes", "target_quantity": 5},
    )
    pledge_response = client.post(
        f"/drives/{drive.id}/pledges",
        json={
            "drive_id": drive.id,
            "item_id": item.id,
            "collection_point_id": point.id,
            "donor_name": "Mona",
            "donor_phone": "01000000000",
            "quantity": 1,
        },
    )

    assert closed.status_code == 200
    assert closed.json()["status"] == "closed"
    assert item_response.status_code == 400
    assert pledge_response.status_code == 400


def test_drive_management_returns_404_for_unknown_drive(api_context) -> None:
    client, _db, _drive, _item, _point = api_context

    item_response = client.post(
        "/drives/999/items",
        json={"name": "Shoes", "target_quantity": 5},
    )
    point_response = client.post(
        "/drives/999/collection-points",
        json={"name": "Hall", "address": "Cairo"},
    )
    close_response = client.post("/drives/999/close")

    assert item_response.status_code == 404
    assert point_response.status_code == 404
    assert close_response.status_code == 404


def test_organiser_drive_dashboard_lists_existing_drive(api_context) -> None:
    client, _db, drive, _item, _point = api_context

    response = client.get("/organiser/drives/view")

    assert response.status_code == 200
    assert "Manage donation drives" in response.text
    assert "Winter Drive" in response.text
    assert "Coats" in response.text
    assert "Main Hall" in response.text
    assert f"/drives/{drive.id}/items" in response.text


def test_organiser_drive_dashboard_shows_empty_state(api_context) -> None:
    client, db, _drive, _item, _point = api_context
    db.query(Drive).delete()
    db.commit()

    response = client.get("/organiser/drives/view")

    assert response.status_code == 200
    assert "No drives created yet." in response.text


def test_public_browse_lists_only_open_drives(api_context) -> None:
    client, db, drive, _item, _point = api_context
    closed_drive = Drive(name="Closed Drive", organiser_name="Omar", status="closed")
    db.add(closed_drive)
    db.commit()

    response = client.get("/browse")

    assert response.status_code == 200
    assert "Winter Drive" in response.text
    assert "Closed Drive" not in response.text
    assert f"/drives/{drive.id}/view" in response.text


def test_public_browse_empty_state(api_context) -> None:
    client, db, _drive, _item, _point = api_context
    db.query(Drive).delete()
    db.commit()

    response = client.get("/browse")

    assert response.status_code == 200
    assert "No open drives right now" in response.text


def test_public_drive_details_show_items_and_active_collection_points(api_context) -> None:
    client, _db, drive, _item, _point = api_context

    response = client.get(f"/drives/{drive.id}/view")

    assert response.status_code == 200
    assert "Winter Drive" in response.text
    assert "Coats" in response.text
    assert "Main Hall" in response.text
    assert "Items needed" in response.text
    assert "Collection points" in response.text


def test_public_drive_details_unknown_drive_returns_404(api_context) -> None:
    client, _db, _drive, _item, _point = api_context

    response = client.get("/drives/999/view")

    assert response.status_code == 404


def test_public_drive_details_render_donor_pledge_form(api_context) -> None:
    client, _db, drive, item, point = api_context

    response = client.get(f"/drives/{drive.id}/view")

    assert response.status_code == 200
    assert 'id="pledge-form"' in response.text
    assert "Make a donation pledge" in response.text
    assert f'value="{item.id}"' in response.text
    assert f'value="{point.id}"' in response.text
    assert 'name="donor_name"' in response.text
    assert 'name="donor_phone"' in response.text
    assert f"/drives/{drive.id}/pledges" in response.text


def test_closed_drive_details_do_not_render_pledge_form(api_context) -> None:
    client, _db, drive, _item, _point = api_context
    client.post(f"/drives/{drive.id}/close")

    response = client.get(f"/drives/{drive.id}/view")

    assert response.status_code == 200
    assert "This drive is closed" in response.text
    assert 'id="pledge-form"' not in response.text


def test_open_drive_without_active_collection_points_cannot_render_pledge_form(
    api_context,
) -> None:
    client, db, drive, _item, point = api_context
    point.is_active = False
    db.commit()

    response = client.get(f"/drives/{drive.id}/view")

    assert response.status_code == 200
    assert "must add at least one needed item and one active collection point" in response.text
    assert 'id="pledge-form"' not in response.text


def test_pending_pledges_page_has_receipt_confirmation_form(api_context) -> None:
    client, _db, drive, item, point = api_context
    created = client.post(
        f"/drives/{drive.id}/pledges",
        json={
            "drive_id": drive.id,
            "item_id": item.id,
            "collection_point_id": point.id,
            "donor_name": "Mona",
            "donor_phone": "01000000000",
            "quantity": 4,
        },
    )
    response = client.get(f"/drives/{drive.id}/pending-pledges/view")

    assert response.status_code == 200
    assert f'data-pledge-id="{created.json()["id"]}"' in response.text
    assert 'name="quantity"' in response.text
    assert "Record receipt" in response.text
    assert f"/drives/{drive.id}/progress/view" in response.text


def test_drive_progress_page_counts_received_items_only(api_context) -> None:
    client, _db, drive, item, point = api_context
    created = client.post(
        f"/drives/{drive.id}/pledges",
        json={
            "drive_id": drive.id,
            "item_id": item.id,
            "collection_point_id": point.id,
            "donor_name": "Mona",
            "donor_phone": "01000000000",
            "quantity": 5,
        },
    )
    client.post(
        f"/pledges/{created.json()['id']}/receive",
        json={"quantity": 2},
    )

    response = client.get(f"/drives/{drive.id}/progress/view")

    assert response.status_code == 200
    assert "Donation progress" in response.text
    assert "2 received of 10" in response.text
    assert "20.0%" in response.text
    assert "8 still needed" in response.text


def test_drive_progress_page_unknown_drive_returns_404(api_context) -> None:
    client, _db, _drive, _item, _point = api_context

    response = client.get("/drives/999/progress/view")

    assert response.status_code == 404



def test_deactivate_collection_point_preserves_old_pledges_and_blocks_new_ones(
    api_context,
) -> None:
    client, _db, drive, item, point = api_context
    existing = client.post(
        f"/drives/{drive.id}/pledges",
        json={
            "drive_id": drive.id,
            "item_id": item.id,
            "collection_point_id": point.id,
            "donor_name": "Mona",
            "donor_phone": "01000000000",
            "quantity": 2,
        },
    )
    assert existing.status_code == 201

    deactivated = client.post(f"/collection-points/{point.id}/deactivate")

    assert deactivated.status_code == 200
    assert deactivated.json()["is_active"] is False

    public_details = client.get(f"/drives/{drive.id}/view")
    assert "Main Hall" not in public_details.text

    new_pledge = client.post(
        f"/drives/{drive.id}/pledges",
        json={
            "drive_id": drive.id,
            "item_id": item.id,
            "collection_point_id": point.id,
            "donor_name": "Omar",
            "donor_phone": "01000000001",
            "quantity": 1,
        },
    )
    assert new_pledge.status_code == 400
    assert "inactive" in new_pledge.json()["detail"]

    pending = client.get(f"/drives/{drive.id}/pending-pledges")
    assert pending.status_code == 200
    assert len(pending.json()) == 1
    assert pending.json()[0]["id"] == existing.json()["id"]


def test_deactivate_unknown_collection_point_returns_404(api_context) -> None:
    client, _db, _drive, _item, _point = api_context

    response = client.post("/collection-points/999/deactivate")

    assert response.status_code == 404


def test_organiser_dashboard_offers_deactivation_for_active_collection_points(
    api_context,
) -> None:
    client, _db, drive, _item, point = api_context

    response = client.get("/organiser/drives/view")

    assert response.status_code == 200
    assert f'data-url="/collection-points/{point.id}/deactivate"' in response.text
    assert "Deactivate collection point" in response.text
