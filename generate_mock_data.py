#!/usr/bin/env python3
"""
Generate mock data for Swatch demo database.
Creates realistic subscription and usage data across multiple organizations and products.
"""

import sqlite3
import random
from datetime import datetime, timedelta
from typing import List, Tuple

# Configuration
ORGS = [
    ("org_001", "Acme Corporation", "ACC001"),
    ("org_002", "TechStart Inc", "TSI002"),
    ("org_003", "Global Enterprises", "GLE003"),
    ("org_004", "Innovation Labs", "INL004"),
    ("org_005", "Cloud Systems Co", "CSC005"),
    ("org_006", "DataFlow Industries", "DFI006"),
    ("org_007", "NextGen Solutions", "NGS007"),
    ("org_008", "Enterprise Dynamics", "EDY008"),
    ("org_009", "Quantum Computing Ltd", "QCL009"),
    ("org_010", "Digital Transformation Group", "DTG010"),
]

PRODUCTS = [
    ("MW02393", "OpenShift Dedicated", "rosa", "Premium", "Production", False),
    ("RH00001", "Red Hat Enterprise Linux", "rhel", "Premium", "Production", False),
    ("RH00002", "Red Hat Enterprise Linux", "rhel", "Standard", "Development/Test", False),
    ("MW00003", "OpenShift Container Platform", "openshift", "Premium", "Production", False),
    ("MW00004", "OpenShift Container Platform", "openshift", "Standard", "Development/Test", False),
    ("BAS0001", "BASILISK", "basilisk", "Premium", "Production", False),
    ("RH00005", "RHEL for SAP", "rhel-sap", "Premium", "Production", False),
]

METRICS = {
    "rosa": ["Cores", "Instance-hours", "Storage-gibibyte-months"],
    "rhel": ["Cores", "Instance-hours", "Sockets"],
    "openshift": ["Cores", "Instance-hours", "Cluster-hours"],
    "basilisk": ["Storage-gibibyte-months", "Instance-hours", "Transfer-gibibytes"],
    "rhel-sap": ["Cores", "Instance-hours", "Sockets"],
}

BILLING_PROVIDERS = ["aws", "azure", "red hat"]

def generate_billing_account_id(provider: str) -> str:
    """Generate realistic billing account IDs."""
    if provider == "aws":
        return f"{random.randint(100000000000, 999999999999)}"
    elif provider == "azure":
        # Azure uses tenant_id;subscription_id format
        tenant = f"{random.randint(10000000, 99999999)}-{random.randint(1000, 9999)}-{random.randint(1000, 9999)}"
        sub_id = f"{random.randint(10000000, 99999999)}-{random.randint(1000, 9999)}-{random.randint(1000, 9999)}"
        return f"{tenant};{sub_id}"
    else:
        return f"rh_{random.randint(100000, 999999)}"

def create_organizations(conn: sqlite3.Connection):
    """Create organization records."""
    cursor = conn.cursor()
    for org_id, org_name, account in ORGS:
        cursor.execute(
            "INSERT INTO organizations (org_id, org_name, account_number) VALUES (?, ?, ?)",
            (org_id, org_name, account)
        )
    conn.commit()
    print(f"Created {len(ORGS)} organizations")

def create_offerings(conn: sqlite3.Connection):
    """Create product offering records."""
    cursor = conn.cursor()
    for sku, name, tag, sla, usage, unlimited in PRODUCTS:
        cursor.execute(
            """INSERT INTO offerings (sku, product_name, product_tag, service_level,
               usage_type, has_unlimited_usage, description)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (sku, name, tag, sla, usage, unlimited, f"{name} - {sla} - {usage}")
        )
    conn.commit()
    print(f"Created {len(PRODUCTS)} product offerings")

def create_subscriptions(conn: sqlite3.Connection):
    """Create subscription records with measurements."""
    cursor = conn.cursor()
    now = datetime.now()
    subscriptions_created = 0
    measurements_created = 0

    for org_id, _, _ in ORGS:
        # Each org gets 2-5 subscriptions
        num_subs = random.randint(2, 5)

        for i in range(num_subs):
            sku, product_name, product_tag, sla, usage, _ = random.choice(PRODUCTS)

            # Subscription dates
            start_months_ago = random.randint(1, 18)
            start_date = now - timedelta(days=start_months_ago * 30)
            end_date = start_date + timedelta(days=365)

            # Billing info
            billing_provider = random.choice(BILLING_PROVIDERS + ["red hat", "red hat"])  # Favor red hat
            billing_provider_id = None
            billing_account_id = None

            if billing_provider in ["aws", "azure"]:
                billing_provider_id = f"{billing_provider}_provider_{random.randint(1000, 9999)}"
                billing_account_id = generate_billing_account_id(billing_provider)

            subscription_id = f"sub_{org_id}_{i+1}_{random.randint(10000, 99999)}"
            subscription_number = f"{random.randint(10000000, 99999999)}"
            quantity = random.choice([1, 2, 4, 8, 16, 32, 64])

            cursor.execute(
                """INSERT INTO subscriptions
                   (subscription_id, subscription_number, sku, org_id, quantity,
                    start_date, end_date, billing_provider, billing_provider_id, billing_account_id)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (subscription_id, subscription_number, sku, org_id, quantity,
                 start_date, end_date, billing_provider, billing_provider_id, billing_account_id)
            )
            subscriptions_created += 1

            # Add capacity measurements
            metrics = METRICS.get(product_tag, ["Cores", "Instance-hours"])
            for metric in metrics:
                for measurement_type in ["PHYSICAL", "HYPERVISOR"]:
                    if measurement_type == "HYPERVISOR" and random.random() > 0.3:
                        continue  # Not all subscriptions have hypervisor capacity

                    # Capacity based on quantity
                    if metric == "Cores":
                        value = quantity * random.randint(2, 8)
                    elif metric == "Instance-hours":
                        value = quantity * 730  # Hours per month
                    elif metric == "Storage-gibibyte-months":
                        value = quantity * random.randint(50, 500)
                    elif metric == "Sockets":
                        value = quantity
                    elif metric == "Cluster-hours":
                        value = quantity * 730
                    else:
                        value = quantity * random.randint(10, 100)

                    cursor.execute(
                        """INSERT INTO subscription_measurements
                           (subscription_id, start_date, metric_id, measurement_type, value)
                           VALUES (?, ?, ?, ?, ?)""",
                        (subscription_id, start_date, metric, measurement_type, value)
                    )
                    measurements_created += 1

    conn.commit()
    print(f"Created {subscriptions_created} subscriptions with {measurements_created} capacity measurements")

def create_usage_events(conn: sqlite3.Connection):
    """Create usage event records."""
    cursor = conn.cursor()
    now = datetime.now()
    events_created = 0
    measurements_created = 0

    # Get all subscriptions to generate usage for
    cursor.execute(
        """SELECT s.subscription_id, s.org_id, o.account_number, s.sku, s.billing_provider,
                  s.billing_account_id, off.product_tag, off.service_level, off.usage_type
           FROM subscriptions s
           JOIN organizations o ON s.org_id = o.org_id
           JOIN offerings off ON s.sku = off.sku"""
    )
    subscriptions = cursor.fetchall()

    for sub_id, org_id, acct, sku, billing_provider, billing_acct, product_tag, sla, usage in subscriptions:
        # Generate hourly usage events for last 7 days
        for day in range(7):
            for hour in range(0, 24, 6):  # Every 6 hours
                timestamp = now - timedelta(days=day, hours=hour)
                expiration = timestamp + timedelta(hours=6)
                instance_id = f"instance_{sub_id}_{random.randint(1000, 9999)}"

                event_type = f"snapshot_{product_tag}"

                cursor.execute(
                    """INSERT INTO usage_events
                       (event_type, org_id, account_number, instance_id, timestamp, expiration,
                        product_tag, service_level, usage_type, billing_provider, billing_account_id)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (event_type, org_id, acct, instance_id, timestamp, expiration,
                     product_tag, sla, usage, billing_provider, billing_acct)
                )
                event_id = cursor.lastrowid
                events_created += 1

                # Add measurements for this event
                metrics = METRICS.get(product_tag, ["Cores", "Instance-hours"])
                for metric in metrics:
                    # Generate realistic usage values
                    if metric == "Cores":
                        value = random.randint(1, 16)
                    elif metric == "Instance-hours":
                        value = random.uniform(0.5, 6.0)
                    elif metric == "Storage-gibibyte-months":
                        value = random.uniform(10, 200)
                    elif metric == "Transfer-gibibytes":
                        value = random.uniform(1, 50)
                    elif metric == "Sockets":
                        value = random.randint(1, 4)
                    elif metric == "Cluster-hours":
                        value = random.uniform(0.5, 6.0)
                    else:
                        value = random.uniform(1, 10)

                    cursor.execute(
                        "INSERT INTO usage_measurements (event_id, metric_id, value) VALUES (?, ?, ?)",
                        (event_id, metric, value)
                    )
                    measurements_created += 1

    conn.commit()
    print(f"Created {events_created} usage events with {measurements_created} measurements")

def create_tally_snapshots(conn: sqlite3.Connection):
    """Create tally snapshot records (aggregated usage)."""
    cursor = conn.cursor()
    now = datetime.now()
    snapshots_created = 0
    measurements_created = 0

    # Create daily tallies for last 30 days per org/product
    for org_id, _, _ in ORGS:
        for _, _, product_tag, sla, usage, _ in PRODUCTS:
            for days_ago in range(30):
                snapshot_date = now - timedelta(days=days_ago)

                billing_provider = random.choice(BILLING_PROVIDERS + ["red hat"])
                billing_account_id = None if billing_provider == "red hat" else generate_billing_account_id(billing_provider)

                cursor.execute(
                    """INSERT INTO tally_snapshots
                       (org_id, product_tag, service_level, usage_type, billing_provider,
                        billing_account_id, snapshot_date, granularity)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (org_id, product_tag, sla, usage, billing_provider, billing_account_id,
                     snapshot_date, "DAILY")
                )
                snapshot_id = cursor.lastrowid
                snapshots_created += 1

                # Add measurements
                metrics = METRICS.get(product_tag, ["Cores", "Instance-hours"])
                for metric in metrics:
                    for measurement_type in ["PHYSICAL"]:
                        # Tally values (usage for the day)
                        if metric == "Cores":
                            value = random.randint(4, 64)
                        elif metric == "Instance-hours":
                            value = random.uniform(10, 24)
                        elif metric == "Storage-gibibyte-months":
                            value = random.uniform(50, 500)
                        else:
                            value = random.uniform(5, 50)

                        cursor.execute(
                            """INSERT INTO tally_measurements
                               (snapshot_id, metric_id, measurement_type, value)
                               VALUES (?, ?, ?, ?)""",
                            (snapshot_id, metric, measurement_type, value)
                        )
                        measurements_created += 1

    conn.commit()
    print(f"Created {snapshots_created} tally snapshots with {measurements_created} measurements")

def create_billable_usage(conn: sqlite3.Connection):
    """Create billable usage records for cloud providers."""
    cursor = conn.cursor()
    now = datetime.now()
    billable_created = 0

    # Create billable usage for AWS/Azure subscriptions
    cursor.execute(
        """SELECT DISTINCT s.org_id, off.product_tag, s.billing_provider, s.billing_account_id
           FROM subscriptions s
           JOIN offerings off ON s.sku = off.sku
           WHERE s.billing_provider IN ('aws', 'azure')"""
    )
    billable_subs = cursor.fetchall()

    for org_id, product_tag, billing_provider, billing_account_id in billable_subs:
        # Generate hourly billable usage for last 7 days
        for days_ago in range(7):
            for hour in range(0, 24, 1):  # Hourly billing
                snapshot_date = now - timedelta(days=days_ago, hours=hour)

                metrics = METRICS.get(product_tag, ["Cores", "Instance-hours"])
                for metric in metrics:
                    # Usage value
                    if metric == "Instance-hours":
                        value = random.uniform(0.5, 4.0)
                    elif metric == "Cores":
                        value = random.randint(2, 16)
                    else:
                        value = random.uniform(1, 20)

                    # 80% chance it's already billed
                    billed_at = snapshot_date + timedelta(hours=random.randint(1, 4)) if random.random() < 0.8 else None

                    cursor.execute(
                        """INSERT INTO billable_usage
                           (org_id, product_tag, billing_provider, billing_account_id,
                            snapshot_date, metric_id, value, billed_at)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                        (org_id, product_tag, billing_provider, billing_account_id,
                         snapshot_date, metric, value, billed_at)
                    )
                    billable_created += 1

    conn.commit()
    print(f"Created {billable_created} billable usage records")

def generate_all_mock_data(db_path: str):
    """Generate all mock data."""
    conn = sqlite3.connect(db_path)

    print("Generating mock data for Swatch demo...")
    create_organizations(conn)
    create_offerings(conn)
    create_subscriptions(conn)
    create_usage_events(conn)
    create_tally_snapshots(conn)
    create_billable_usage(conn)

    conn.close()
    print(f"\nMock data generation complete! Database: {db_path}")

if __name__ == "__main__":
    import sys
    db_path = sys.argv[1] if len(sys.argv) > 1 else "swatch.db"
    generate_all_mock_data(db_path)
