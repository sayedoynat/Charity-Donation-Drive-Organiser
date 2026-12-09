# Charity Donation Drive Organizer

A web application for organizing item-based charity donation drives, collecting donor pledges, confirming received items, and tracking progress toward targets.

## MVP decisions

- **Backend:** Python 3.12+ with FastAPI.
- **Frontend:** Server-rendered HTML templates.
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

Open `http://127.0.0.1:8000/health` to check the service.

### Run tests and lint

```bash
pytest
ruff check .
```

Coverage is enforced at 80% or higher in the test configuration.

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

The initial product backlog, estimation approach, and forecast are in [docs/week4](docs/week4/).
