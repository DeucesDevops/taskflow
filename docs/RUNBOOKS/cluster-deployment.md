# Cluster deployment

This runbook provisions real Azure resources. Do not run it for offline validation. Use `make local-verify`, Helm rendering, and Terraform's mocked-provider tests instead.

1. Authenticate with `az login` and export `TF_VAR_subscription_id` and `TF_VAR_tenant_id`.
2. Bootstrap state once, following [SETUP.md](../SETUP.md).
3. Prepare the selected environment's backend and tfvars. Replace the example domain, API CIDRs and Entra administrator group IDs. Confirm the identity running Terraform can create Azure role assignments and administer the cluster.
4. Run the plan and two-stage apply from the repository root. Review the plan before apply. No workflow applies Terraform automatically.
5. Delegate DNS to the `dns_name_servers` output.
6. Create the four Key Vault secrets from SETUP.md. Access the vault through its private network or explicitly allowed operator IP, with a suitable data-plane role.
7. Manually publish the five scanned images to ACR. A successful build without `publish=true` does not publish images.
8. For production, dispatch the promotion workflow with the published image SHA and merge its dev-to-main tag changes before bootstrapping the Application. Prepare a local Application values file with non-secret endpoint overrides under `valuesObject`: `image.registry`, `ingress.host`, `postgres.host` and `postgres.user`. Set `environment` to the chosen environment and keep `targetRevision: main`. Keep production image tags in the committed `helm/taskflow/values-production.yaml`; overriding them in `valuesObject` would mask future promotions. For a dev deployment, explicitly supply the five published SHA tags under `valuesObject.services` because the base chart's `dev` tags are examples. For production, retain secure cookies.
9. Bootstrap the Application explicitly: `helm upgrade --install taskflow-application ./helm/taskflow-argocd-application --namespace argocd -f /path/to/environment-application-values.yaml`. Installing Argo CD alone does not create a TaskFlow Application.
10. Inspect the rendered Application, ExternalSecret readiness, image availability and DNS/TLS, then manually sync TaskFlow. Automatic sync is disabled initially. Enable it only after the first rollout is verified.
11. Run the public API smoke checks against the HTTPS frontend. Confirm alerts, the TaskFlow dashboard, broker metrics and the backup/restore procedure separately.

The apply script installs platform controllers, the issuer, secret store, TaskFlow alerts and dashboard. The application bootstrap remains explicit so example image and database settings cannot silently deploy.

Stage 1 must finish before Helm runs. If stage 2 fails because the API is still provisioning, inspect the failure and rerun the apply only after resolving access or readiness. Check the Terraform state before retrying; avoid creating a second environment accidentally.

Offline passing checks do not establish Azure permissions, quotas, region/SKU availability, DNS delegation, current chart-image availability or a successful live rollout.
