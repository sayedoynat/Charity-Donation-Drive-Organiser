from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Drive
from app.schemas import (
    CollectionPointCreate,
    CollectionPointRead,
    DriveCreate,
    DriveRead,
    ItemCreate,
    ItemProgressRead,
    ItemRead,
    PendingPledgeRead,
    PledgeCreate,
    PledgeRead,
    ReceiptCreate,
)
from app.services.drives import (
    add_collection_point,
    add_item,
    close_drive,
    create_drive,
    deactivate_collection_point,
    get_drive,
    list_drives,
    list_open_drives,
)
from app.services.pledges import (
    confirm_received,
    create_pledge,
    get_item_progress,
    get_pending_pledges,
)

app = FastAPI(
    title="Charity Donation Drive Organizer1",
    description="Manage donation drives, pledges, received items, and progress.",
    version="0.1.0",
)
templates = Jinja2Templates(
    directory=str(Path(__file__).resolve().parent.parent / "templates")
)


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    """Return the application health status."""
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home() -> str:
    """Return a temporary landing page until the MVP screens are implemented."""
    return """
    <!doctype html>
    <html lang="en">
      <head><meta charset="utf-8"><title>Charity Donation Drive Organizer</title></head>
      <body>
        <main>
          <h1>Charity Donation Drive Organizer</h1>
          <p>Explore open donation drives or manage your campaign.</p>
          <p><a href="/browse">Browse donation drives</a></p>
          <p><a href="/organiser/drives/view">Organiser dashboard</a></p>
        </main>
      </body>
    </html>
    """


@app.post(
    "/drives/{drive_id}/pledges",
    response_model=PledgeRead,
    status_code=status.HTTP_201_CREATED,
    tags=["pledges"],
)
def submit_pledge(
    drive_id: int,
    payload: PledgeCreate,
    db: Annotated[Session, Depends(get_db)],
) -> PledgeRead:
    """Submit a donor pledge to an open drive."""
    if payload.drive_id != drive_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The drive ID in the URL does not match the request body.",
        )
    try:
        return create_pledge(
            db,
            drive_id=drive_id,
            item_id=payload.item_id,
            collection_point_id=payload.collection_point_id,
            donor_name=payload.donor_name,
            donor_phone=payload.donor_phone,
            quantity=payload.quantity,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@app.get(
    "/drives/{drive_id}/pending-pledges",
    response_model=list[PendingPledgeRead],
    tags=["pledges"],
)
def read_pending_pledges(
    drive_id: int,
    db: Annotated[Session, Depends(get_db)],
    collection_point_id: int | None = None,
    item_id: int | None = None,
) -> list[PendingPledgeRead]:
    """List all outstanding pledges across a drive's collection points."""
    try:
        return get_pending_pledges(
            db,
            drive_id=drive_id,
            collection_point_id=collection_point_id,
            item_id=item_id,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@app.get(
    "/drives/{drive_id}/pending-pledges/view",
    response_class=HTMLResponse,
    include_in_schema=False,
)
def pending_pledges_page(
    drive_id: int,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    collection_point_id: int | None = None,
    item_id: int | None = None,
) -> HTMLResponse:
    """Render the drive-wide pending pledges screen for volunteers."""
    drive = db.get(Drive, drive_id)
    if drive is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Drive was not found.",
        )

    pledges = get_pending_pledges(
        db,
        drive_id=drive_id,
        collection_point_id=collection_point_id,
        item_id=item_id,
    )
    return templates.TemplateResponse(
        request=request,
        name="pending_pledges.html",
        context={
            "drive": drive,
            "pledges": pledges,
            "collection_points": drive.collection_points,
            "items": drive.items,
            "selected_collection_point_id": collection_point_id,
            "selected_item_id": item_id,
        },
    )


@app.post(
    "/pledges/{pledge_id}/receive",
    response_model=PledgeRead,
    tags=["receipts"],
)
def record_received_items(
    pledge_id: int,
    payload: ReceiptCreate,
    db: Annotated[Session, Depends(get_db)],
) -> PledgeRead:
    """Record a full or partial receipt for a pledge."""
    try:
        return confirm_received(db, pledge_id=pledge_id, quantity=payload.quantity)
    except ValueError as exc:
        message = str(exc)
        error_status = (
            status.HTTP_404_NOT_FOUND
            if message == "Pledge was not found."
            else status.HTTP_400_BAD_REQUEST
        )
        raise HTTPException(status_code=error_status, detail=message) from exc


@app.get(
    "/items/{item_id}/progress",
    response_model=ItemProgressRead,
    tags=["progress"],
)
def read_item_progress(
    item_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> ItemProgressRead:
    """Return item progress based only on received quantities."""
    try:
        return get_item_progress(db, item_id=item_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@app.post(
    "/drives",
    response_model=DriveRead,
    status_code=status.HTTP_201_CREATED,
    tags=["drives"],
)
def create_donation_drive(
    payload: DriveCreate,
    db: Annotated[Session, Depends(get_db)],
) -> DriveRead:
    """Create a donation drive."""
    try:
        return create_drive(
            db,
            name=payload.name,
            organiser_name=payload.organiser_name,
            description=payload.description,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/drives", response_model=list[DriveRead], tags=["drives"])
def get_donation_drives(
    db: Annotated[Session, Depends(get_db)],
) -> list[DriveRead]:
    """List all donation drives."""
    return list_drives(db)


@app.post(
    "/drives/{drive_id}/items",
    response_model=ItemRead,
    status_code=status.HTTP_201_CREATED,
    tags=["drives"],
)
def create_drive_item(
    drive_id: int,
    payload: ItemCreate,
    db: Annotated[Session, Depends(get_db)],
) -> ItemRead:
    """Add an item and target quantity to a drive."""
    try:
        return add_item(
            db,
            drive_id=drive_id,
            name=payload.name,
            description=payload.description,
            target_quantity=payload.target_quantity,
        )
    except ValueError as exc:
        error_status = 404 if str(exc) == "Drive was not found." else 400
        raise HTTPException(status_code=error_status, detail=str(exc)) from exc


@app.post(
    "/drives/{drive_id}/collection-points",
    response_model=CollectionPointRead,
    status_code=status.HTTP_201_CREATED,
    tags=["drives"],
)
def create_drive_collection_point(
    drive_id: int,
    payload: CollectionPointCreate,
    db: Annotated[Session, Depends(get_db)],
) -> CollectionPointRead:
    """Add a collection point to a drive."""
    try:
        return add_collection_point(
            db,
            drive_id=drive_id,
            name=payload.name,
            address=payload.address,
            contact_details=payload.contact_details,
        )
    except ValueError as exc:
        error_status = 404 if str(exc) == "Drive was not found." else 400
        raise HTTPException(status_code=error_status, detail=str(exc)) from exc


@app.post(
    "/collection-points/{collection_point_id}/deactivate",
    response_model=CollectionPointRead,
    tags=["drives"],
)
def deactivate_drive_collection_point(
    collection_point_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> CollectionPointRead:
    """Deactivate a collection point while preserving its existing pledges."""
    try:
        return deactivate_collection_point(
            db, collection_point_id=collection_point_id
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post(
    "/drives/{drive_id}/close",
    response_model=DriveRead,
    tags=["drives"],
)
def close_donation_drive(
    drive_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> DriveRead:
    """Close a drive and stop accepting new pledges."""
    try:
        return close_drive(db, drive_id=drive_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get(
    "/organiser/drives/view",
    response_class=HTMLResponse,
    include_in_schema=False,
)
def organiser_drives_page(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
) -> HTMLResponse:
    """Render the organiser dashboard for managing drives and resources."""
    return templates.TemplateResponse(
        request=request,
        name="organiser_drives.html",
        context={"drives": list_drives(db)},
    )



@app.get(
    "/drives/{drive_id}/progress/view",
    response_class=HTMLResponse,
    include_in_schema=False,
)
def drive_progress_page(
    drive_id: int,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
) -> HTMLResponse:
    """Render received-quantity progress for every item in a drive."""
    drive = db.get(Drive, drive_id)
    if drive is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Drive was not found.",
        )
    progress_items = [
        {"item": item, "progress": get_item_progress(db, item_id=item.id)}
        for item in drive.items
    ]
    return templates.TemplateResponse(
        request=request,
        name="drive_progress.html",
        context={"drive": drive, "progress_items": progress_items},
    )


@app.get("/browse", response_class=HTMLResponse, include_in_schema=False)
def browse_open_drives_page(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
) -> HTMLResponse:
    """Render the public directory of currently open donation drives."""
    return templates.TemplateResponse(
        request=request,
        name="browse_drives.html",
        context={"drives": list_open_drives(db)},
    )


@app.get(
    "/drives/{drive_id}/view",
    response_class=HTMLResponse,
    include_in_schema=False,
)
def public_drive_details_page(
    drive_id: int,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
) -> HTMLResponse:
    """Render a public drive details page with its needed items and points."""
    drive = get_drive(db, drive_id=drive_id)
    if drive is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Drive was not found.",
        )
    return templates.TemplateResponse(
        request=request,
        name="drive_detail.html",
        context={"drive": drive},
    )
