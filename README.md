# Charity Donation Drive Organizer

A web application for organizing item-based charity donation drives, collecting donor pledges, confirming received items, and tracking progress toward targets.

## MVP decisions

- **Backend:** Python 3.12+ with FastAPI.
- **Frontend:** Server-rendered HTML templates.
- **Database:** PostgreSQL for shared/deployed environments; SQLite is supported for local development and tests.
- **ORM and migrations:** SQLAlchemy 2.x and Alembic.
- **Donor identification:** Name and phone number; no donor account system in the MVP.
- **Donation type:** Physical items only. Monetary donations are out of scope.
- **Delivery:** Every pledge is associated with a collection point.
- **Progress rule:** Only confirmed received quantities count toward actual progress.
- **Volunteer visibility:** Volunteers can view all pledges across every collection point within the selected drive.

## Project setup

### Requirements

- Python 3.12+
- pip

### Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

The default local database is SQLite at `./charity.db`.

### Run with Docker Compose

Requirements: Docker Engine and the Docker Compose plugin.

```bash
cp .env.example .env
# Edit .env and set a strong POSTGRES_PASSWORD.
docker compose up --build -d
```

Compose starts the FastAPI application and PostgreSQL. The application waits until PostgreSQL is healthy, applies Alembic migrations automatically, and then starts Uvicorn. The PostgreSQL data is stored in the named `postgres_data` volume.

Open the application at `http://localhost:8000`, the API documentation at `http://localhost:8000/docs`, and the health endpoint at `http://localhost:8000/health`. Change `APP_PORT` in `.env` to use a different host port.

Useful commands:

```bash
docker compose ps
docker compose logs -f app
docker compose logs -f db
docker compose down
```

`docker compose down` keeps the database volume. To delete the database data as well, use `docker compose down -v` (destructive).

### Configure PostgreSQL

Set `DATABASE_URL` before starting the application. The PostgreSQL driver is psycopg 3.

```bash
export DATABASE_URL="postgresql+psycopg://USER:PASSWORD@HOST:5432/charity_db"
```

Do not commit database credentials or `.env` files.

### Apply database migrations

```bash
alembic upgrade head
```

Create a new migration after changing ORM models:

```bash
alembic revision --autogenerate -m "describe schema change"
alembic upgrade head
```

### Run tests and lint

```bash
pytest
ruff check .
```

Coverage is enforced at 80% or higher in the test configuration.

## Initial data model

- **Drive:** organiser-owned campaign, status, name, and description.
- **Item:** a needed physical item and its target quantity within a drive.
- **CollectionPoint:** an active or inactive delivery location for a drive.
- **Pledge:** donor name and phone, pledged and received quantities, and references to its drive, item, and collection point.

Database constraints enforce positive target and pledge quantities, non-negative received quantities, and received quantity not exceeding pledged quantity. The pledge service validates that the item and collection point belong to the same drive as the pledge, that the drive is open, that the collection point is active, and that the aggregate pledged quantity does not exceed the target. PostgreSQL item-row locking serializes concurrent pledge attempts for the same item. Receipt confirmation supports partial and full receipts, and progress is calculated from received quantities only.

## Drive management

Organisers can create drives, add needed items with target quantities, add collection points, and close a drive. The public `/browse` page lists only open drives, and each drive has a public details page showing its requested items and active collection points. Drive names and item/collection-point names must be non-empty. Item targets must be positive, and item and collection-point names are unique within each drive. Closed drives reject new items, collection points, and donor pledges.

## API endpoints

The interactive API documentation is available at `/docs` when the application is running.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/browse` | Browse open donation drives (HTML) |
| GET | `/drives/{drive_id}/view` | View public drive details, needed items, and active collection points (HTML) |
| GET | `/organiser/drives/view` | Render the organiser drive management dashboard (HTML) |
| GET | `/drives` | List donation drives |
| POST | `/drives` | Create a donation drive |
| POST | `/drives/{drive_id}/items` | Add a needed item and target quantity |
| POST | `/drives/{drive_id}/collection-points` | Add a collection point |
| POST | `/drives/{drive_id}/close` | Close a donation drive |
| POST | `/drives/{drive_id}/pledges` | Submit a donor pledge |
| GET | `/drives/{drive_id}/pending-pledges` | List outstanding pledges across all collection points in a drive (JSON) |
| GET | `/drives/{drive_id}/pending-pledges/view` | Render the volunteer pending-pledges screen with receipt controls (HTML) |
| POST | `/pledges/{pledge_id}/receive` | Record a full or partial receipt |
| GET | `/items/{item_id}/progress` | Read progress based on received items |\n| GET | `/drives/{drive_id}/progress/view` | View a progress bar for every item in a drive (HTML) |
| GET | `/health` | Health check |

The pending-pledges endpoints exclude fully received pledges and show donor details, item, collection point, pledged quantity, received quantity, outstanding quantity, and receipt status. The HTML view includes an empty state, filters for collection point and item, and a receipt form for recording a full or partial quantity. The drive progress page displays one progress bar per item; only confirmed received quantities count toward the target, never unreceived pledges. Optional query parameters `collection_point_id` and `item_id` filter the list. For example:

```http
GET /drives/1/pending-pledges?collection_point_id=2&item_id=3
```

Example pledge request:

```json
{
  "drive_id": 1,
  "item_id": 1,
  "collection_point_id": 1,
  "donor_name": "Mona",
  "donor_phone": "01000000000",
  "quantity": 3
}
```

Example receipt request:

```json
{
  "quantity": 2
}
```

The pledge and receipt endpoints return validation errors with HTTP 400. Missing pledge, drive, or progress resources return HTTP 404.

## Development workflow

1. Create a branch from `master` using `feature/CDDO-<issue>-short-description` or `fix/CDDO-<issue>-short-description`.
2. Keep each pull request focused on one Jira story.
3. Include the Jira key in the branch name and pull request title.
4. Add or update tests for every behavior change.
5. Run tests and lint locally before requesting review.
6. Merge only after review and a successful CI run.

## Definition of Done

- Acceptance criteria are met.
- Automated tests cover the change.
- Test coverage remains at least 80%.
- Ruff reports no lint errors.
- Pull request is reviewed and approved by a teammate.
- CI passes and the change is merged into `master`.

## Product documentation

The initial product backlog, estimation approach, and forecast are in [docs/week4](docs/week4/). The refined backlog and sprint plan are in [docs/product](docs/product/).
