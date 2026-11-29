# Pipelines

| Workflow | What it does |
| --- | --- |
| `ci.yaml` | Matrix of frontend, auth, projects, tasks, and notifications. Each runs lint, typecheck, and tests. Separate jobs render Helm charts, check subnet ranges, and run the complete Compose stack, smoke/isolation checks, and persistence across container recreation. |
| `security.yaml` | Gitleaks, SonarQube when its token and host are configured, Trivy filesystem scan, Checkov with `config/policies`. |
| `build-push.yaml` | Build each service image, Trivy image scan and SPDX SBOM on pushes and PRs. Azure login and ACR push run only for a manual dispatch with `publish=true`. No client secret. |
| `terraform.yaml` | `fmt -check` and `validate` for every module and both roots. Azure plans run only for a manual dispatch with `azure_plan=true`, using OIDC. The plan job is skipped when the Azure client, tenant, subscription, or state storage settings are absent. |
| `deploy.yaml` | Manual dispatch and GitHub environment `production` approval, then rewrite the five image tags in `helm/taskflow/values-production.yaml` and push to `dev`. Review and merge a dev-to-main PR before Argo CD sees the promoted tags. |

Service checks match the Dockerfiles and the README:

- Frontend and auth: `npm run typecheck` and `npm test`
- Projects: Maven `validate`, `compiler:compile`, and `verify` on Java 21
- Tasks: `gofmt`, `go vet`, `go test -race`, and `go build` on Go 1.26.10
- Notifications: `compileall` and `unittest` on Python 3.13

Node services have no separate ESLint config, so the TypeScript compiler is the lint step.

Argo CD watches `helm/taskflow` on `main`. Automatic sync is disabled initially; enable it only after configuring and validating the intended cluster. Production value files are `values.yaml` plus `values-production.yaml`. Dev uses `values.yaml` only.

Pushes, pull requests and merges perform validation only: no Azure login, plan, apply, image publication or deployment is automatic. Manual publish and promotion are future operations; do not dispatch them during offline validation. A green Terraform validation checks configuration and provider schemas, not Azure quotas, permissions, region availability or a live rollout.

Terraform also runs offline plans with mocked Azure, Kubernetes, Helm and Random providers for both roots, plus PostgreSQL password validation tests. These jobs never contact Azure or load its backend. The AKS module is overridden in the root tests; its provider schema is checked separately by `terraform validate`.

Dependency updates from the existing Dependabot proposals are included and the old vulnerability exemptions have been removed. High/critical image findings remain a failing gate. Runtime images and the Go toolchain are pinned to the digests checked during validation.
