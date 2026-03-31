"""
Database operations for Swatch MCP server.
"""

import sqlite3
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from contextlib import contextmanager

class SwatchDatabase:
    """Database interface for Swatch data."""

    def __init__(self, db_path: str):
        self.db_path = db_path

    @contextmanager
    def get_connection(self):
        """Get database connection."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def query_subscriptions(
        self,
        org_id: Optional[str] = None,
        product_tag: Optional[str] = None,
        billing_provider: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Query subscriptions with filters."""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            query = """
                SELECT
                    s.subscription_id,
                    s.subscription_number,
                    s.org_id,
                    o.org_name,
                    s.sku,
                    off.product_name,
                    off.product_tag,
                    off.service_level,
                    off.usage_type,
                    s.quantity,
                    s.start_date,
                    s.end_date,
                    s.billing_provider,
                    s.billing_account_id,
                    GROUP_CONCAT(
                        sm.metric_id || ':' || sm.measurement_type || '=' || sm.value,
                        '; '
                    ) as capacity_measurements
                FROM subscriptions s
                JOIN organizations o ON s.org_id = o.org_id
                JOIN offerings off ON s.sku = off.sku
                LEFT JOIN subscription_measurements sm ON
                    s.subscription_id = sm.subscription_id AND
                    s.start_date = sm.start_date
                WHERE 1=1
            """

            params = []

            if org_id:
                query += " AND s.org_id = ?"
                params.append(org_id)

            if product_tag:
                query += " AND off.product_tag = ?"
                params.append(product_tag)

            if billing_provider:
                query += " AND s.billing_provider = ?"
                params.append(billing_provider)

            if start_date:
                query += " AND s.start_date >= ?"
                params.append(start_date)

            if end_date:
                query += " AND s.end_date <= ?"
                params.append(end_date)

            query += " GROUP BY s.subscription_id, s.start_date"
            query += " ORDER BY s.start_date DESC LIMIT ?"
            params.append(limit)

            cursor.execute(query, params)
            rows = cursor.fetchall()

            return [dict(row) for row in rows]

    def query_usage_data(
        self,
        org_id: str,
        product_tag: Optional[str] = None,
        metric_id: Optional[str] = None,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None,
        limit: int = 1000
    ) -> List[Dict[str, Any]]:
        """Query usage event data."""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            query = """
                SELECT
                    e.event_id,
                    e.event_type,
                    e.org_id,
                    e.instance_id,
                    e.timestamp,
                    e.product_tag,
                    e.service_level,
                    e.usage_type,
                    e.billing_provider,
                    m.metric_id,
                    m.value
                FROM usage_events e
                JOIN usage_measurements m ON e.event_id = m.event_id
                WHERE e.org_id = ?
            """

            params = [org_id]

            if product_tag:
                query += " AND e.product_tag = ?"
                params.append(product_tag)

            if metric_id:
                query += " AND m.metric_id = ?"
                params.append(metric_id)

            if start_time:
                query += " AND e.timestamp >= ?"
                params.append(start_time)

            if end_time:
                query += " AND e.timestamp <= ?"
                params.append(end_time)

            query += " ORDER BY e.timestamp DESC LIMIT ?"
            params.append(limit)

            cursor.execute(query, params)
            rows = cursor.fetchall()

            return [dict(row) for row in rows]

    def query_contracts(
        self,
        org_id: Optional[str] = None,
        subscription_number: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Query contract data."""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            query = """
                SELECT
                    c.contract_id,
                    c.org_id,
                    o.org_name,
                    c.subscription_number,
                    c.sku,
                    c.product_id,
                    c.start_date,
                    c.end_date,
                    c.billing_provider,
                    c.billing_account_id
                FROM contracts c
                LEFT JOIN organizations o ON c.org_id = o.org_id
                WHERE 1=1
            """

            params = []

            if org_id:
                query += " AND c.org_id = ?"
                params.append(org_id)

            if subscription_number:
                query += " AND c.subscription_number = ?"
                params.append(subscription_number)

            query += " ORDER BY c.start_date DESC LIMIT ?"
            params.append(limit)

            cursor.execute(query, params)
            rows = cursor.fetchall()

            return [dict(row) for row in rows]

    def get_capacity_report(
        self,
        org_id: str,
        product_tag: Optional[str] = None,
        days: int = 7
    ) -> Dict[str, Any]:
        """Generate capacity vs usage report."""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Get subscription capacity
            capacity_query = """
                SELECT
                    off.product_tag,
                    off.product_name,
                    sm.metric_id,
                    sm.measurement_type,
                    SUM(sm.value) as total_capacity
                FROM subscriptions s
                JOIN offerings off ON s.sku = off.sku
                JOIN subscription_measurements sm ON
                    s.subscription_id = sm.subscription_id AND
                    s.start_date = sm.start_date
                WHERE s.org_id = ?
                    AND s.start_date <= datetime('now')
                    AND (s.end_date IS NULL OR s.end_date >= datetime('now'))
            """

            params = [org_id]

            if product_tag:
                capacity_query += " AND off.product_tag = ?"
                params.append(product_tag)

            capacity_query += " GROUP BY off.product_tag, off.product_name, sm.metric_id, sm.measurement_type"

            cursor.execute(capacity_query, params)
            capacity_rows = cursor.fetchall()

            # Get recent usage (last N days)
            cutoff_date = (datetime.now() - timedelta(days=days)).isoformat()

            usage_query = """
                SELECT
                    t.product_tag,
                    t.snapshot_date,
                    tm.metric_id,
                    tm.measurement_type,
                    AVG(tm.value) as avg_usage,
                    MAX(tm.value) as peak_usage
                FROM tally_snapshots t
                JOIN tally_measurements tm ON t.snapshot_id = tm.snapshot_id
                WHERE t.org_id = ?
                    AND t.snapshot_date >= ?
            """

            params = [org_id, cutoff_date]

            if product_tag:
                usage_query += " AND t.product_tag = ?"
                params.append(product_tag)

            usage_query += " GROUP BY t.product_tag, tm.metric_id, tm.measurement_type"

            cursor.execute(usage_query, params)
            usage_rows = cursor.fetchall()

            # Combine data
            report = {
                "org_id": org_id,
                "report_period_days": days,
                "generated_at": datetime.now().isoformat(),
                "capacity_by_product": {},
                "usage_by_product": {},
                "utilization_by_product": {}
            }

            # Process capacity
            for row in capacity_rows:
                product = row["product_tag"]
                if product not in report["capacity_by_product"]:
                    report["capacity_by_product"][product] = {
                        "product_name": row["product_name"],
                        "metrics": {}
                    }

                metric_key = f"{row['metric_id']}:{row['measurement_type']}"
                report["capacity_by_product"][product]["metrics"][metric_key] = row["total_capacity"]

            # Process usage
            for row in usage_rows:
                product = row["product_tag"]
                if product not in report["usage_by_product"]:
                    report["usage_by_product"][product] = {"metrics": {}}

                metric_key = f"{row['metric_id']}:{row['measurement_type']}"
                report["usage_by_product"][product]["metrics"][metric_key] = {
                    "avg": row["avg_usage"],
                    "peak": row["peak_usage"]
                }

            # Calculate utilization
            for product in report["capacity_by_product"]:
                if product in report["usage_by_product"]:
                    report["utilization_by_product"][product] = {}
                    capacity_metrics = report["capacity_by_product"][product]["metrics"]
                    usage_metrics = report["usage_by_product"][product]["metrics"]

                    for metric_key in capacity_metrics:
                        if metric_key in usage_metrics:
                            capacity = capacity_metrics[metric_key]
                            avg_usage = usage_metrics[metric_key]["avg"]
                            peak_usage = usage_metrics[metric_key]["peak"]

                            if capacity > 0:
                                avg_util = (avg_usage / capacity) * 100
                                peak_util = (peak_usage / capacity) * 100
                            else:
                                avg_util = 0
                                peak_util = 0

                            report["utilization_by_product"][product][metric_key] = {
                                "avg_utilization_pct": round(avg_util, 2),
                                "peak_utilization_pct": round(peak_util, 2),
                                "capacity": capacity,
                                "avg_usage": round(avg_usage, 2),
                                "peak_usage": round(peak_usage, 2)
                            }

            return report

    def list_organizations(self, limit: int = 100) -> List[Dict[str, Any]]:
        """List all organizations."""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            query = """
                SELECT
                    o.org_id,
                    o.org_name,
                    o.account_number,
                    COUNT(DISTINCT s.subscription_id) as subscription_count,
                    COUNT(DISTINCT off.product_tag) as product_count
                FROM organizations o
                LEFT JOIN subscriptions s ON o.org_id = s.org_id
                LEFT JOIN offerings off ON s.sku = off.sku
                GROUP BY o.org_id, o.org_name, o.account_number
                ORDER BY o.org_name
                LIMIT ?
            """

            cursor.execute(query, [limit])
            rows = cursor.fetchall()

            return [dict(row) for row in rows]

    def get_billable_usage(
        self,
        org_id: Optional[str] = None,
        billing_provider: Optional[str] = None,
        days: int = 7,
        unbilled_only: bool = False,
        limit: int = 1000
    ) -> List[Dict[str, Any]]:
        """Get billable usage data."""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cutoff_date = (datetime.now() - timedelta(days=days)).isoformat()

            query = """
                SELECT
                    b.usage_id,
                    b.org_id,
                    o.org_name,
                    b.product_tag,
                    b.billing_provider,
                    b.billing_account_id,
                    b.snapshot_date,
                    b.metric_id,
                    b.value,
                    b.billed_at,
                    CASE WHEN b.billed_at IS NULL THEN 1 ELSE 0 END as is_unbilled
                FROM billable_usage b
                LEFT JOIN organizations o ON b.org_id = o.org_id
                WHERE b.snapshot_date >= ?
            """

            params = [cutoff_date]

            if org_id:
                query += " AND b.org_id = ?"
                params.append(org_id)

            if billing_provider:
                query += " AND b.billing_provider = ?"
                params.append(billing_provider)

            if unbilled_only:
                query += " AND b.billed_at IS NULL"

            query += " ORDER BY b.snapshot_date DESC, b.org_id LIMIT ?"
            params.append(limit)

            cursor.execute(query, params)
            rows = cursor.fetchall()

            return [dict(row) for row in rows]
