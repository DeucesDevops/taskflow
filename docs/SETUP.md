# Platform setup

Prerequisites: Azure CLI, Terraform 1.9.8 (the version tested in CI), kubectl, kubelogin, Helm, envsubst (gettext), and Python 3. The subscription needs permission to register resource providers and create role assignments.

## State

```sh
export TF_VAR_subscription_id="<subscription-guid>"
export TF_VAR_tenant_id="<tenant-guid>"
BOOTSTRAP_CONFIRM=apply ./scripts/bootstrap-state.sh
```

`az login` must already succeed. The script creates `rg-taskflow-tfstate`, a storage account, and a private blob container. Locking is the blob lease taken by the `azurerm` backend. Copy the `backend_hcl` output to `terraform/environments/dev/backend.hcl` and `terraform/environments/production/backend.hcl`, and set `key` to `dev.tfstate` or `production.tfstate`.

Do not commit `backend.hcl`, `terraform.tfvars`, or any password.

## Environment

```sh
cd terraform/environments/dev
cp backend.hcl.example backend.hcl
cp terraform.tfvars.example terraform.tfvars
```

Run the following Make commands from the repository root, not from the environment directory. Set `domain_name` to the real DNS zone. Set `api_server_authorized_ip_ranges` to your operator/runner public CIDRs; its RFC 5737 default cannot reach a cluster. Set `admin_group_object_ids` to an Entra group containing the operator and confirm AKS RBAC access before stage 2. Set `TF_VAR_postgres_administrator_password` when managed Postgres is enabled. The password must be URL-safe and at least 16 characters.

```sh
make plan ENV=dev
APPLY_CONFIRM=apply make apply ENV=dev
make kubeconfig ENV=dev
```

`make apply` is two-stage. Stage 1 creates the resource group, network, AKS, registry, DNS, backup storage, and identities. Stage 2 installs Helm releases and renders the cert-manager issuer and ClusterSecretStore. The default region is `uksouth`.

## Key Vault names

Create these secrets in the environment vault. Values stay out of git.

| Secret | Used by |
| --- | --- |
| `postgres-password` | auth, projects, tasks |
| `redis-url` | auth and notifications. Use a `rediss://` URL on port 6380. |
| `jwt-secret` | auth. At least 32 bytes. |
| `demo-password` | auth bootstrap user |

RabbitMQ's password is generated into the `rabbitmq-connection` secret in the `taskflow` namespace. It is not a Key Vault value and it is not in the repository.

## DNS

Delegate the domain to the `dns_name_servers` output. external-dns and cert-manager both use the zone.

## GitHub

Store the identity output `github_client_id` as `AZURE_CLIENT_ID`, plus `AZURE_TENANT_ID` and `AZURE_SUBSCRIPTION_ID`. These are identifiers for `azure/login`, not a client secret. For plan on pull requests, also set `TF_STATE_RESOURCE_GROUP`, `TF_STATE_STORAGE_ACCOUNT`, `TF_STATE_CONTAINER`, and optionally `TF_DOMAIN_NAME` and `ACR_LOGIN_SERVER` / `ACR_NAME`.

Pushes do not sign in to Azure. Manually dispatch `build-push.yaml` with `publish=true` only when you intend to publish images to an existing registry. Manually dispatch `terraform.yaml` with `azure_plan=true` only when you intend to read Azure for a plan. Local CLI operations use your Azure CLI login; GitHub opts into OIDC through `ARM_USE_OIDC=true`.

Protect the GitHub environment named `production` with required reviewers. That gate is what `deploy.yaml` waits on.

The application chart deliberately keeps example endpoints until an environment exists. Supply the real registry, PostgreSQL host/user and ingress host before syncing. For production, promote an existing scanned SHA through the committed production values file; keep those tags out of Application overrides so future promotions remain effective. The Argo CD application chart supports these non-secret overrides through `valuesObject`; use a private local values file when bootstrapping, as described in the cluster runbook. Never put database passwords or Redis connection strings in Helm values.

For GitHub to access the state backend, also set `tfstate_storage_account_id` in each environment from the bootstrap output so Terraform grants its federated identity the blob data role. Setting only the backend's account/container names does not grant data access.
