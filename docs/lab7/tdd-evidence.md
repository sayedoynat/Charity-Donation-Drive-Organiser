# Lab 7 — TDD Evidence: Deactivate a Collection Point

## User story

As a donation-drive organiser, I want to deactivate a collection point so that donors can no longer choose it, while the organisation retains its historical pledge records.

## Acceptance criteria

1. An organiser can deactivate an existing collection point.
2. Deactivation updates `is_active` to `false`; it does not delete the collection point.
3. The public drive details page no longer offers or displays the inactive point.
4. New pledges submitted to the inactive point are rejected.
5. Existing pledges linked to that point remain visible in the volunteer pending-pledges list.
6. Deactivating an unknown collection point returns HTTP 404.

## TDD cycle

### Red — test before implementation

Commit: `6dc5427` — `test: specify collection point deactivation behavior first`

The acceptance test was added to `tests/test_api.py` before the service or endpoint existed. It exercises the full workflow: create an existing pledge, call the not-yet-implemented deactivation endpoint, check the public page, attempt a new pledge, and verify that the original pledge remains.

The test-only pull-request CI run #56 failed at the pytest step, while Ruff passed. This is the Red evidence: the new acceptance test was present before the endpoint/service implementation. After the service and API endpoint were added, CI run #57 passed Ruff, pytest, migration validation, Compose validation, and Docker image build. A second UI acceptance test was then added first; CI run #61 failed at pytest while Ruff passed because the dashboard action had not yet been implemented. Both Red runs and the Green runs are linked here: [run #56](https://github.com/sayedoynat/Charity-Donation-Drive-Organiser/actions/runs/48490528229), [run #57](https://github.com/sayedoynat/Charity-Donation-Drive-Organiser/actions/runs/48490572653), [run #61](https://github.com/sayedoynat/Charity-Donation-Drive-Organiser/actions/runs/48490729982), and [run #62](https://github.com/sayedoynat/Charity-Donation-Drive-Organiser/actions/runs/48490750403). Run #62 passed Ruff, pytest, Alembic migration validation, Docker Compose validation, and Docker image build after the organiser dashboard button was implemented. The work is tracked in [PR #4](https://github.com/sayedoynat/Charity-Donation-Drive-Organiser/pull/4).

### Green — minimum implementation

- `app/services/drives.py`: add `deactivate_collection_point`, setting `is_active=False` and committing without deleting the record.
- `app/main.py`: expose `POST /collection-points/{collection_point_id}/deactivate`, returning the updated collection point and HTTP 404 for an unknown ID.
- Existing public drive template filters collection points by `is_active`.
- Existing pledge service rejects inactive collection points, and the pending-pledges query retains existing pledge records.

### Refactor / regression checks

Run the complete test suite and Ruff after implementation:

```bash
pytest -v
ruff check .
```

## Evidence and limitations

The two separate commits preserve the intended test-first order: acceptance test first, implementation second. A Git commit sequence is evidence of the workflow for this new feature; it does not retroactively prove that older features were developed using TDD.
