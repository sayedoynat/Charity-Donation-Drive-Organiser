# Initial Sprint Plan

All sprint records are currently in the **Future** state. Do not start a sprint until the team completes planning, confirms availability, and agrees on story estimates.

## Sprint 0 — Foundation

**Goal:** Establish the FastAPI foundation, CI quality gates, Docker packaging, core data model, and MVP wireframes.

| Issue | Work | Estimate |
|---|---|---:|
| CDDO-24 | FastAPI foundation, CI, tests, Dockerfile | Not estimated |
| CDDO-25 | Core relational data model and migrations | Not estimated |
| CDDO-26 | MVP wireframes for organiser, donor, and volunteer | Not estimated |

Sprint 0 is intentionally short (the working plan is two days). Dates are not set yet. CDDO-25 proposes PostgreSQL + SQLAlchemy 2.x + Alembic, pending team confirmation.

## Sprint 1 — Manage and discover drives

**Goal:** Deliver the organiser's core donation-drive setup and make active drives discoverable to donors.

| Issue | Work | Points |
|---|---|---:|
| CDDO-5 | Create a donation drive | 3 |
| CDDO-6 | Add needed items | 2 |
| CDDO-7 | Set target quantities | 2 |
| CDDO-9 | Browse available donation drives | 3 |
| CDDO-14 | Manage collection points | 3 |
| **Total** | | **13** |

## Sprint 2 — Donor pledges

**Goal:** Enable donors to browse needed items, select a collection point, submit pledges, and prevent over-pledging.

| Issue | Work | Points |
|---|---|---:|
| CDDO-10 | View needed items | 2 |
| CDDO-11 | Select item and quantity | 2 |
| CDDO-12 | Select collection point | 2 |
| CDDO-13 | Submit a pledge | 3 |
| CDDO-15 | View pending pledges | 3 |
| CDDO-20 | Prevent pledges above remaining target | To estimate |
| **Known total** | | **12 + unestimated work** |

## Sprint 3 — Receipt and progress

**Goal:** Enable volunteers to confirm full or partial receipts and provide accurate pledged-versus-received progress.

| Issue | Work | Points |
|---|---|---:|
| CDDO-8 | Close a donation drive | 3 |
| CDDO-16 | Confirm received items | 5 |
| CDDO-17 | View pledged quantity | 2 |
| CDDO-18 | View received quantity | 2 |
| CDDO-19 | View progress bars | 3 |
| CDDO-23 | Validate received quantities and partial receipts | To estimate |
| **Known total** | | **15 + unestimated work** |

## Backlog items not yet committed to a sprint

- CDDO-21 — Organiser views created drives (new; estimate in Planning Poker).
- CDDO-22 — Donor sees pledge confirmation (new; estimate in Planning Poker).

## Planning notes

- Existing estimates are historical starting points, not a substitute for team Planning Poker.
- CDDO-20 and CDDO-23 must be estimated before final sprint commitment.
- Sprint 1–3 have no dates yet. Set dates only when the team confirms its actual start date and availability.
- Revisit Sprint 2/3 scope after Sprint 1 velocity is known.
- Sprint 0 tasks are tracked in Jira: CDDO-24, CDDO-25, and CDDO-26.
- CDDO-24 is linked to GitHub PR #1.
