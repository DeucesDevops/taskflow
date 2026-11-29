# These providers are mocked: no Azure login, state backend or cluster is used.
mock_provider "azurerm" {}
mock_provider "kubernetes" {}
mock_provider "helm" {}
mock_provider "random" {}

override_module {
  target  = module.cluster
  outputs = {
    id                                   = "/subscriptions/00000000-0000-0000-0000-000000000001/resourceGroups/rg-test/providers/Microsoft.ContainerService/managedClusters/aks-test"
    name                                 = "aks-test"
    host                                 = "https://127.0.0.1:6443"
    cluster_ca_certificate               = "bW9jay1jYQ=="
    oidc_issuer_url                      = "https://issuer.example.test/"
    kube_config                          = "mock-kubeconfig"
    key_vault_secrets_provider_object_id = "00000000-0000-0000-0000-000000000003"
    kubelet_identity                     = {
      client_id                 = "00000000-0000-0000-0000-000000000004"
      object_id                 = "00000000-0000-0000-0000-000000000005"
      user_assigned_identity_id = "/subscriptions/00000000-0000-0000-0000-000000000001/resourceGroups/rg-test/providers/Microsoft.ManagedIdentity/userAssignedIdentities/kubelet"
    }
  }
}

variables {
  subscription_id                 = "00000000-0000-0000-0000-000000000001"
  tenant_id                       = "00000000-0000-0000-0000-000000000002"
  domain_name                     = "example.test"
  postgres_administrator_password = join("", ["mock", "only", "not", "a", "real", "credential"])
}

run "managed_services_plan" {
  command = plan

  assert {
    condition     = length(module.postgres) == 1 && length(module.redis) == 1
    error_message = "Managed data services must be planned when enabled."
  }
}

run "external_services_plan" {
  command = plan

  variables {
    enable_managed_postgres         = false
    enable_managed_redis            = false
    postgres_administrator_password = null
  }

  assert {
    condition     = length(module.postgres) == 0 && length(module.redis) == 0
    error_message = "Disabled managed services must not create cloud resources."
  }
}
