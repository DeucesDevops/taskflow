# Pipelines

| Workflow | What it does |
| --- | --- |
| `ci.yaml` | Matrix of frontend, auth, projects, tasks, and notifications. Each runs lint, typecheck, and tests. Separate jobs render Helm charts, check subnet ranges, and run the complete Compose stack, smoke/isolation checks, and persistence across container recreation. |
| `security.yaml` | Gitleaks, SonarQube when its token and host are configured, Trivy filesystem scan, Checkov with `config/policies`. |
| `build-push.yaml` | Build each service image, Trivy image scan and SPDX SBOM on pushes and PRs. Azure login and ACR push run only for a manual dispatch with `publish=true`. No client secret. |
| `terraform.yaml` | `fmt -check` and `validate` for every module and both roots. Azure plans run only for a manual dispatch with `azure_plan=true`, using OIDC. The plan job is skipped when the Azure client, tenant, subscription, or state storage settings are absent. |
| `deploy.yaml` | Manual dispatch and GitHub environment `production` approval, then rewrite the five image tags in `helm/taskflow/values-production.yaml` and push to `dev` for Argo CD. |

Service checks match the Dockerfiles and the README:

- Frontend and auth: `npm run typecheck` and `npm test`
- Projects: Maven `validate`, `compiler:compile`, and `verify` on Java 21
- Tasks: `gofmt`, `go vet`, `go test -race`, and `go build` on Go 1.26.10
- Notifications: `compileall` and `unittest` on Python 3.13

Node services have no separate ESLint config, so the TypeScript compiler is the lint step.

Argo CD watches `helm/taskflow` on `dev`. Production value files are `values.yaml` plus `values-production.yaml`. Dev uses `values.yaml` only.

Pushes, pull requests and merges perform validation only: no Azure login, plan, apply, image publication or deployment is automatic. Manual publish and promotion are future operations; do not dispatch them during offline validation. A green Terraform validation checks configuration and provider schemas, not Azure quotas, permissions, region availability or a live rollout.
