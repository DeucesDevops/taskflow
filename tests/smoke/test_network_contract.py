"""Check that environment subnet defaults are valid, disjoint VNet ranges."""
import ipaddress
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]


class NetworkContractTest(unittest.TestCase):
    def test_environment_cidrs(self):
        for environment in ("dev", "production"):
            with self.subTest(environment=environment):
                text = (ROOT / "terraform/environments" / environment / "variables.tf").read_text()
                def default(name):
                    block = re.search(r'variable "' + name + r'"\s*{([^}]+)}', text).group(1)
                    return re.search(r'default\s*=\s*\[?"([^"]+)"', block).group(1)
                vnet = ipaddress.ip_network(default("address_space"), strict=True)
                subnets = [ipaddress.ip_network(default(name), strict=True) for name in (
                    "nodes_subnet_prefix", "pods_subnet_prefix", "ingress_subnet_prefix",
                    "postgres_subnet_prefix", "private_endpoint_subnet_prefix",
                )]
                for index, subnet in enumerate(subnets):
                    self.assertTrue(subnet.subnet_of(vnet))
                    for other in subnets[index + 1:]:
                        self.assertFalse(subnet.overlaps(other), f"{subnet} overlaps {other}")
                service = ipaddress.ip_network(default("service_cidr"), strict=True)
                self.assertFalse(service.overlaps(vnet))
                self.assertIn(ipaddress.ip_address(default("dns_service_ip")), service)
