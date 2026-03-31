#!/usr/bin/env python3
"""
Test script for Swatch MCP server.
Verifies database connectivity and basic queries.
"""

import os
import sys
from database import SwatchDatabase

def test_database():
    """Test database operations."""

    db_path = os.environ.get("DATABASE_PATH", "swatch.db")

    if not os.path.exists(db_path):
        print(f"❌ Database not found: {db_path}")
        print("Please run: python setup_database.py")
        return False

    print(f"✓ Database found: {db_path}\n")

    db = SwatchDatabase(db_path)

    # Test 1: List organizations
    print("Test 1: List Organizations")
    print("-" * 60)
    orgs = db.list_organizations(limit=5)
    print(f"Found {len(orgs)} organizations")
    for org in orgs[:3]:
        print(f"  - {org['org_name']} ({org['org_id']}): {org['subscription_count']} subscriptions")
    print()

    # Test 2: Query subscriptions
    print("Test 2: Query Subscriptions")
    print("-" * 60)
    if orgs:
        test_org = orgs[0]['org_id']
        subs = db.query_subscriptions(org_id=test_org, limit=3)
        print(f"Found {len(subs)} subscriptions for {test_org}")
        for sub in subs:
            print(f"  - {sub['product_name']} ({sub['product_tag']})")
            print(f"    SKU: {sub['sku']}, Quantity: {sub['quantity']}")
            print(f"    Billing: {sub['billing_provider']}")
        print()

    # Test 3: Capacity report
    print("Test 3: Capacity Report")
    print("-" * 60)
    if orgs:
        test_org = orgs[0]['org_id']
        report = db.get_capacity_report(org_id=test_org, days=7)
        print(f"Capacity report for {test_org}:")
        print(f"  Report period: {report['report_period_days']} days")
        print(f"  Products with capacity: {len(report['capacity_by_product'])}")

        for product, data in report['utilization_by_product'].items():
            print(f"\n  Product: {product}")
            for metric, util in data.items():
                print(f"    {metric}:")
                print(f"      Capacity: {util['capacity']}")
                print(f"      Avg Usage: {util['avg_usage']} ({util['avg_utilization_pct']}%)")
                print(f"      Peak Usage: {util['peak_usage']} ({util['peak_utilization_pct']}%)")
        print()

    # Test 4: Usage data
    print("Test 4: Usage Data")
    print("-" * 60)
    if orgs:
        test_org = orgs[0]['org_id']
        usage = db.query_usage_data(org_id=test_org, limit=5)
        print(f"Found {len(usage)} usage events for {test_org}")
        for event in usage[:3]:
            print(f"  - {event['event_type']} @ {event['timestamp']}")
            print(f"    Metric: {event['metric_id']} = {event['value']}")
        print()

    # Test 5: Billable usage
    print("Test 5: Billable Usage")
    print("-" * 60)
    billable = db.get_billable_usage(days=7, limit=10)
    print(f"Found {len(billable)} billable usage records")
    unbilled = [b for b in billable if b['is_unbilled']]
    print(f"  Unbilled: {len(unbilled)}")
    print(f"  Billed: {len(billable) - len(unbilled)}")
    if billable:
        print(f"\n  Sample billable usage:")
        for record in billable[:3]:
            status = "UNBILLED" if record['is_unbilled'] else "BILLED"
            print(f"    - {record['org_id']}: {record['product_tag']}")
            print(f"      {record['metric_id']} = {record['value']} ({status})")
    print()

    print("="* 60)
    print("✓ All tests passed!")
    print("="* 60)
    print("\nNext steps:")
    print("1. Add MCP server to Claude Code settings:")
    print("   ~/.claude/mcp.json")
    print("\n2. Example configuration:")
    print("""
    {
      "mcpServers": {
        "swatch": {
          "command": "python",
          "args": ["%s"],
          "env": {
            "DATABASE_PATH": "%s"
          }
        }
      }
    }
    """ % (
        os.path.abspath("server.py"),
        os.path.abspath(db_path)
    ))

    return True

if __name__ == "__main__":
    try:
        success = test_database()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
