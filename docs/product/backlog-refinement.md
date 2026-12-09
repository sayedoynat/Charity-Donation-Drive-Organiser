# Backlog Refinement and Jira Story Mapping

## Product decisions

- Backend: Python + FastAPI.
- Frontend: server-rendered HTML templates.
- Donor identity in the MVP: name and phone number; no donor accounts.
- Sprint length: two weeks.
- Donations are physical items only; monetary donations are out of scope.

## Jira epics

| Epic | Name | Ownership |
|---|---|---|
| CDDO-1 | Manage Donation Drives | Organiser workflows and collection points |
| CDDO-2 | Pledge Donations | Donor browsing and pledging |
| CDDO-3 | Confirm Received Donations | Volunteer receipt confirmation |
| CDDO-4 | Track Donation Progress | Pledged, received, and target progress |

## Current Jira story inventory

| Jira key | Epic | Story | Current points |
|---|---|---|---:|
| CDDO-5 | CDDO-1 | Create a donation drive | 3 |
| CDDO-6 | CDDO-1 | Add needed items | 2 |
| CDDO-7 | CDDO-1 | Set target quantities | 2 |
| CDDO-8 | CDDO-1 | Close a donation drive (edit removed from MVP) | 3 |
| CDDO-9 | CDDO-2 | Browse available donation drives | 3 |
| CDDO-10 | CDDO-2 | View needed items | 2 |
| CDDO-11 | CDDO-2 | Select item and quantity | 2 |
| CDDO-12 | CDDO-2 | Select a collection point | 2 |
| CDDO-13 | CDDO-2 | Submit a pledge | 3 |
| CDDO-14 | CDDO-1 | Manage collection point information | 3 |
| CDDO-15 | CDDO-3 | View pending pledges | 3 |
| CDDO-16 | CDDO-3 | Confirm received items | 5 |
| CDDO-17 | CDDO-4 | View pledged quantity | 2 |
| CDDO-18 | CDDO-4 | View received quantity | 2 |
| CDDO-19 | CDDO-4 | View progress bars | 3 |
| CDDO-20 | CDDO-2 | Prevent pledges above remaining target | To estimate |
| CDDO-21 | CDDO-1 | View drives created by organiser | To estimate |
| CDDO-22 | CDDO-2 | Show pledge confirmation | To estimate |
| CDDO-23 | CDDO-3 | Validate received quantities and partial receipts | To estimate |

There are currently 19 stories: 15 estimated stories totalling 40 points, and 4 new stories awaiting Planning Poker. Do not treat 40 as the final backlog estimate.

## Mapping to the original GitHub document

The original `docs/week4/stories.md` uses local IDs US-01 to US-15. These are not the Jira issue keys and should not be used as substitutes for them.

| Original GitHub story | Jira mapping |
|---|---|
| US-01 Create a Donation Drive | CDDO-5 |
| US-02 Add Needed Items | CDDO-6 |
| US-03 Set Target Quantities | CDDO-7 |
| US-04 View Created Donation Drives | CDDO-21 |
| US-05 Browse Available Donation Drives | CDDO-9 |
| US-06 View Needed Items | CDDO-10 |
| US-07 Select Items and Quantities | CDDO-11 |
| US-08 Select a Collection Point | CDDO-12 |
| US-09 Submit a Donation Pledge | CDDO-13 |
| US-10 View Pledge Confirmation | CDDO-22 |
| US-11 View Pending Pledges | CDDO-15 |
| US-12 Confirm Received Items | CDDO-16 |
| US-13 Validate Received Quantities | CDDO-23 |
| US-14 View Donation Quantities | CDDO-17 and CDDO-18 |
| US-15 View Donation Progress Bars | CDDO-19 |

Additional Jira scope:
- CDDO-8 is a separate close-drive story; editing a drive is deferred from the MVP.
- CDDO-14 is collection-point management and now belongs to CDDO-1.
- CDDO-20 is the explicit over-pledging business-rule story.

## Business rules

1. Pledged quantity must not exceed the remaining target quantity.
2. Remaining quantity is target quantity minus valid pledged quantity.
3. Only confirmed received quantities count toward actual donation progress.
4. Received quantity must be positive and cannot exceed the outstanding pledged quantity.
5. Partial receipt is supported; a pledge remains pending until fully received.
6. Each pledge is associated with one active collection point.
7. Donors are identified by name and phone number in the MVP.
8. Donations are physical items only.

## Decisions still required during refinement

- Confirm whether volunteers can see all pledges or only pledges for their assigned collection point.
- Run Planning Poker for CDDO-20 through CDDO-23 and revisit existing estimates if scope changes.
- Confirm final priority ordering; the current Jira priority labels are not a sprint commitment.
- Confirm Sprint 1 capacity from team availability before assigning work.

## Draft Definition of Done

- Acceptance criteria are met.
- Tests are added or updated.
- Coverage is at least 80%.
- Ruff passes.
- A teammate reviews the pull request.
- CI passes.
- The pull request is merged into `master`.
