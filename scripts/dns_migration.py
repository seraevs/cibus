#!/usr/bin/env python3
"""
Application Discovery and Migration Script

This script reads on-prem server inventory and checks Azure Private DNS Zone
for existing records. If records are missing, it generates Terraform .tfvars
entries for creating them.

Requirements:
    pip install azure-identity azure-mgmt-privatedns

Usage:
    python dns_migration.py --inventory onprem_inventory.json --output dns_records.auto.tfvars
"""

import json
import sys
import argparse
from typing import Dict, List, Optional
from pathlib import Path

from azure.identity import DefaultAzureCredential
from azure.mgmt.privatedns import PrivateDnsManagementClient
from azure.core.exceptions import ResourceNotFoundError


class DNSMigrationTool:
    """Tool for discovering on-prem servers and migrating DNS records to Azure."""

    def __init__(
        self,
        subscription_id: str,
        resource_group: str,
        dns_zone_name: str
    ):
        """
        Initialize the DNS migration tool.

        Args:
            subscription_id: Azure subscription ID
            resource_group: Resource group containing the DNS zone
            dns_zone_name: Name of the private DNS zone
        """
        self.subscription_id = subscription_id
        self.resource_group = resource_group
        self.dns_zone_name = dns_zone_name
        
        # Authenticate using DefaultAzureCredential (supports multiple auth methods)
        self.credential = DefaultAzureCredential()
        self.dns_client = PrivateDnsManagementClient(
            self.credential,
            self.subscription_id
        )

    def load_inventory(self, inventory_file: Path) -> List[Dict[str, str]]:
        """
        Load on-prem inventory from JSON file.

        Args:
            inventory_file: Path to inventory JSON file

        Returns:
            List of server dictionaries with 'name' and 'ip' keys

        Raises:
            FileNotFoundError: If inventory file doesn't exist
            json.JSONDecodeError: If inventory file is invalid JSON
        """
        with open(inventory_file, 'r') as f:
            inventory = json.load(f)
        
        # Validate inventory structure
        if not isinstance(inventory, list):
            raise ValueError("Inventory must be a list of servers")
        
        for server in inventory:
            if 'name' not in server or 'ip' not in server:
                raise ValueError(
                    f"Invalid server entry: {server}. Must have 'name' and 'ip' fields"
                )
        
        return inventory

    def check_dns_record_exists(self, record_name: str) -> bool:
        """
        Check if a DNS A record exists in the Azure Private DNS Zone.

        Args:
            record_name: Name of the DNS record to check

        Returns:
            True if record exists, False otherwise
        """
        try:
            self.dns_client.record_sets.get(
                resource_group_name=self.resource_group,
                private_zone_name=self.dns_zone_name,
                relative_record_set_name=record_name,
                record_type='A'
            )
            return True
        except ResourceNotFoundError:
            return False
        except Exception as e:
            print(f"Warning: Error checking record {record_name}: {e}")
            return False

    def generate_tfvars_entry(
        self,
        servers: List[Dict[str, str]]
    ) -> str:
        """
        Generate Terraform .tfvars content for missing DNS records.

        Args:
            servers: List of servers to create DNS records for

        Returns:
            Terraform .tfvars formatted string
        """
        tfvars_content = "# Auto-generated DNS records from on-prem migration\n"
        tfvars_content += "dns_records = {\n"
        
        for server in servers:
            # Sanitize server name for Terraform map key
            key = server['name'].replace('.', '_').replace('-', '_')
            tfvars_content += f'  "{key}" = {{\n'
            tfvars_content += f'    name = "{server["name"]}"\n'
            tfvars_content += f'    ip   = "{server["ip"]}"\n'
            tfvars_content += f'  }}\n'
        
        tfvars_content += "}\n"
        return tfvars_content

    def discover_and_migrate(
        self,
        inventory_file: Path,
        output_file: Optional[Path] = None
    ) -> Dict[str, any]:
        """
        Main method to discover servers and generate migration plan.

        Args:
            inventory_file: Path to on-prem inventory JSON
            output_file: Optional path to write .tfvars output

        Returns:
            Dictionary with migration summary
        """
        print(f"Loading inventory from {inventory_file}...")
        inventory = self.load_inventory(inventory_file)
        print(f"Found {len(inventory)} servers in inventory")

        missing_records = []
        existing_records = []

        print(f"\nChecking DNS records in zone: {self.dns_zone_name}")
        for server in inventory:
            name = server['name']
            print(f"  Checking {name}...", end=" ")
            
            if self.check_dns_record_exists(name):
                print("EXISTS")
                existing_records.append(server)
            else:
                print("MISSING")
                missing_records.append(server)

        # Generate summary
        summary = {
            'total_servers': len(inventory),
            'existing_records': len(existing_records),
            'missing_records': len(missing_records),
            'servers_to_migrate': missing_records
        }

        # Print summary
        print(f"\n{'='*60}")
        print("Migration Summary:")
        print(f"  Total servers in inventory: {summary['total_servers']}")
        print(f"  Existing DNS records:       {summary['existing_records']}")
        print(f"  Missing DNS records:        {summary['missing_records']}")
        print(f"{'='*60}\n")

        if missing_records:
            tfvars_content = self.generate_tfvars_entry(missing_records)
            
            if output_file:
                print(f"Writing Terraform .tfvars to {output_file}")
                with open(output_file, 'w') as f:
                    f.write(tfvars_content)
            else:
                print("Generated Terraform .tfvars content:")
                print("-" * 60)
                print(tfvars_content)
                print("-" * 60)
        else:
            print("All servers already have DNS records in Azure!")

        return summary


def main():
    """Main entry point for the script."""
    parser = argparse.ArgumentParser(
        description='Discover on-prem servers and migrate DNS records to Azure'
    )
    parser.add_argument(
        '--inventory',
        type=Path,
        required=True,
        help='Path to on-prem inventory JSON file'
    )
    parser.add_argument(
        '--output',
        type=Path,
        help='Output path for generated .tfvars file'
    )
    parser.add_argument(
        '--subscription-id',
        required=True,
        help='Azure subscription ID'
    )
    parser.add_argument(
        '--resource-group',
        required=True,
        help='Resource group name containing the DNS zone'
    )
    parser.add_argument(
        '--dns-zone',
        required=True,
        help='Private DNS zone name (e.g., cibus.internal)'
    )

    args = parser.parse_args()

    try:
        tool = DNSMigrationTool(
            subscription_id=args.subscription_id,
            resource_group=args.resource_group,
            dns_zone_name=args.dns_zone
        )
        
        summary = tool.discover_and_migrate(
            inventory_file=args.inventory,
            output_file=args.output
        )
        
        # Exit with appropriate code
        sys.exit(0 if summary['missing_records'] == 0 else 1)
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(2)


if __name__ == '__main__':
    main()


# TODO: Add support for CNAME records
# TODO: Implement batch DNS record creation directly via Azure SDK
# TODO: Add validation for IP address format
# TODO: Support multiple DNS zones
# TODO: Add dry-run mode to preview changes without writing files
