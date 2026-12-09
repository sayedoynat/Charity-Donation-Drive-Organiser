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

Database constraints enforce positive target and pledge quantities, non-negative received quantities, and received quantity not exceeding pledged quantity. The application service layer must additionally validate that the item and collection point belong to the same drive as the pledge, that the drive is open, and that the aggregate pledged quantity does not exceed the target. Aggregate target validation must be performed transactionally to avoid concurrent over-pledging.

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
