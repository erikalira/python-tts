# Handoff: stream notifications (add-stream-notifications)

**Branch:** `feat/live-integration`. HEAD `1e887ba` plus uncommitted edits from
the review-fix round: compose, docs, `src/`, tests and the change artifacts.

**Change:** `openspec/changes/add-stream-notifications/`. The proposal, spec,
design and tasks are authoritative. `tasks.md` 7.4 records every review and how
each finding was resolved.

## State

- Implemented: groups 1–6 plus task 4.4 (`/streams remove` with autocomplete).
- Reviews done after the last code edit: Archie (pre- and post-implementation),
  Gard, Pipe, then Quinn on the fix round. None vetoed.
- Last validation on this state:
  - `.venv/bin/python -m pytest tests/unit -q`: 776 passed, 1 skipped,
    coverage 81.68%.
  - Boundary test, `ruff check` and `ruff format --check`: pass.
  - `docker compose -f docker-compose.prod.yml config -q` and
    `docker compose -f docker-compose.postgres.yml config -q`: pass.
  - `openspec validate add-stream-notifications --strict`: valid.
  - `graphify update .`: done.

## Open

1. **2.1:** apply `deploy/postgres/003_stream_notifications.sql` twice against a
   real Postgres. The sandbox has no docker or psql. Command:

   ```
   docker run --rm -e POSTGRES_PASSWORD=x -v "$PWD/deploy/postgres:/docker-entrypoint-initdb.d:ro" postgres:16
   ```

   Then run `psql -v ON_ERROR_STOP=1 -f` on 003 a second time.
2. **2.2:** `kubectl kustomize deploy/k8s/base | grep -c 003_stream`
   (kubectl is not installed in the sandbox).
3. **7.3:** manual E2E on a test server with real `TWITCH_CLIENT_ID` and
   `TWITCH_CLIENT_SECRET`. The user does this one.
4. **Spencer drift check:** docs vs code vs spec. This change is HIGH, so it
   runs before sync or archive.
5. **Release notes:** the repo convention is not yet checked. Find the
   changelog or release-notes location and draft an entry. Version impact is
   minor (new feature).
6. Commit the fix round when the user asks, then sync and archive the change
   via `/opsx:archive`.

Open LOW items, not acted on:

- Markdown escaping adds `\_` inside raw URLs that appear in stream titles.
- No test asserts the escaped category.

Incidental finding: before this change, tests leaked `.env` values
(`FISH_AUDIO` and others) into `os.environ` across modules. The container test
file is now guarded with an autouse fixture. Other modules were not audited.
