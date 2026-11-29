# Application checks

Run the focused tests from each service directory, then the Compose smoke checks from the repository root. Commands are in the [README](../README.md).

`scripts/smoke.py` checks liveness, readiness, sign-in, the httpOnly session cookie, unauthenticated access, cross-origin rejection, project creation, task status changes, notifications, and sign-out.

`scripts/milestone2_smoke.py` checks registration, pagination, project editing, membership, assignment, comments, isolation, notifications, and archival.

`scripts/check-isolation.mjs` uses a temporary account to confirm one user cannot list, read, or change another user's project, tasks, or notification feed. It removes the temporary records when it finishes.

Notification Redis tests are skipped unless `NOTIFICATION_TEST_REDIS_URL` points at a disposable Redis database. They check deduplication, ordering, the 100-item cap, user separation, and expiry.

The auth integration suite and the task-service PostgreSQL test are opt-in and must target disposable databases, not the Compose development volume.

## Validation without Azure

The CI workflow now starts the complete Docker Compose application on a disposable GitHub runner. It runs both public API smoke scripts, service isolation, the real Redis tests, and a persistence check across `docker compose down` / `up` without deleting volumes. These are local-container tests on the runner; they do not test an Azure deployment or prove a particular developer machine is configured.

The Helm job lints both charts, renders production values, and runs the chart, subnet and committed-secret checks. The Terraform workflow initializes with `-backend=false` and validates all modules and both environment roots. Ordinary pushes do not authenticate to Azure.

To reproduce application checks on your own machine:

```sh
./scripts/setup.sh
docker compose up --build --wait --wait-timeout 300
python3 scripts/smoke.py
python3 scripts/milestone2_smoke.py
docker compose exec -T auth-service node --input-type=module < scripts/check-isolation.mjs
python3 scripts/persistence_smoke.py seed /tmp/taskflow-persistence.json
docker compose down
docker compose up --wait --wait-timeout 300
python3 scripts/persistence_smoke.py check /tmp/taskflow-persistence.json
```

The persistence check temporarily saves a session cookie beside its state file with owner-only permissions; keep that file private and remove both files if the check is interrupted. Use the same configuration for both phases. The smoke scripts create clearly named test data.
