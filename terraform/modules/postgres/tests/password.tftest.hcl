mock_provider "azurerm" {}

variables {
  name                = "psql-taskflow-test"
  resource_group_name = "rg-taskflow-test"
  delegated_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000001/resourceGroups/rg-test/providers/Microsoft.Network/virtualNetworks/vnet-test/subnets/postgres"
  virtual_network_id  = "/subscriptions/00000000-0000-0000-0000-000000000001/resourceGroups/rg-test/providers/Microsoft.Network/virtualNetworks/vnet-test"
}

run "missing_password" {
  command         = plan
  expect_failures = [terraform_data.password_required]
}

run "short_password" {
  command = plan
  variables {
    administrator_password = join("", ["too", "short"])
  }
  expect_failures = [terraform_data.password_required]
}

run "valid_password" {
  command = plan
  variables {
    administrator_password = join("", ["mock", "only", "not", "a", "real", "credential"])
  }
}
