-- Swatch Demo Database Schema
-- Simplified schema based on actual Swatch entities for demonstration purposes

-- Organizations table
CREATE TABLE IF NOT EXISTS organizations (
    org_id TEXT PRIMARY KEY,
    org_name TEXT NOT NULL,
    account_number TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Product offerings table
CREATE TABLE IF NOT EXISTS offerings (
    sku TEXT PRIMARY KEY,
    product_name TEXT NOT NULL,
    product_tag TEXT NOT NULL,
    service_level TEXT,  -- Premium, Standard, Self-Support
    usage_type TEXT,     -- Production, Development/Test, Disaster Recovery
    has_unlimited_usage BOOLEAN DEFAULT 0,
    description TEXT
);

-- Subscriptions table (from Candlepin Pools)
CREATE TABLE IF NOT EXISTS subscriptions (
    subscription_id TEXT NOT NULL,
    subscription_number TEXT,
    sku TEXT NOT NULL,
    org_id TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    start_date TIMESTAMP NOT NULL,
    end_date TIMESTAMP,
    billing_provider TEXT,      -- aws, azure, red hat, _ANY
    billing_provider_id TEXT,
    billing_account_id TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (subscription_id, start_date),
    FOREIGN KEY (sku) REFERENCES offerings(sku),
    FOREIGN KEY (org_id) REFERENCES organizations(org_id)
);

-- Subscription measurements (capacity)
CREATE TABLE IF NOT EXISTS subscription_measurements (
    subscription_id TEXT NOT NULL,
    start_date TIMESTAMP NOT NULL,
    metric_id TEXT NOT NULL,
    measurement_type TEXT NOT NULL,  -- PHYSICAL, HYPERVISOR, VIRTUAL
    value REAL NOT NULL,
    PRIMARY KEY (subscription_id, start_date, metric_id, measurement_type),
    FOREIGN KEY (subscription_id, start_date) REFERENCES subscriptions(subscription_id, start_date)
);

-- Contracts table
CREATE TABLE IF NOT EXISTS contracts (
    contract_id TEXT PRIMARY KEY,
    org_id TEXT NOT NULL,
    subscription_number TEXT,
    sku TEXT,
    product_id TEXT,
    vendor_product_code TEXT,
    start_date TIMESTAMP NOT NULL,
    end_date TIMESTAMP,
    billing_provider TEXT,
    billing_provider_id TEXT,
    billing_account_id TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (org_id) REFERENCES organizations(org_id)
);

-- Usage events table (telemetry data)
CREATE TABLE IF NOT EXISTS usage_events (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type TEXT NOT NULL,
    org_id TEXT NOT NULL,
    account_number TEXT,
    instance_id TEXT NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    expiration TIMESTAMP,
    product_tag TEXT NOT NULL,
    service_level TEXT,
    usage_type TEXT,
    billing_provider TEXT,
    billing_account_id TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (org_id) REFERENCES organizations(org_id)
);

-- Usage measurements
CREATE TABLE IF NOT EXISTS usage_measurements (
    event_id INTEGER NOT NULL,
    metric_id TEXT NOT NULL,
    value REAL NOT NULL,
    PRIMARY KEY (event_id, metric_id),
    FOREIGN KEY (event_id) REFERENCES usage_events(event_id)
);

-- Tally snapshots (aggregated usage)
CREATE TABLE IF NOT EXISTS tally_snapshots (
    snapshot_id INTEGER PRIMARY KEY AUTOINCREMENT,
    org_id TEXT NOT NULL,
    product_tag TEXT NOT NULL,
    service_level TEXT,
    usage_type TEXT,
    billing_provider TEXT,
    billing_account_id TEXT,
    snapshot_date TIMESTAMP NOT NULL,
    granularity TEXT NOT NULL,  -- HOURLY, DAILY, WEEKLY, MONTHLY
    FOREIGN KEY (org_id) REFERENCES organizations(org_id)
);

-- Tally measurements
CREATE TABLE IF NOT EXISTS tally_measurements (
    snapshot_id INTEGER NOT NULL,
    metric_id TEXT NOT NULL,
    measurement_type TEXT NOT NULL,
    value REAL NOT NULL,
    PRIMARY KEY (snapshot_id, metric_id, measurement_type),
    FOREIGN KEY (snapshot_id) REFERENCES tally_snapshots(snapshot_id)
);

-- Billable usage (for billing producers)
CREATE TABLE IF NOT EXISTS billable_usage (
    usage_id INTEGER PRIMARY KEY AUTOINCREMENT,
    org_id TEXT NOT NULL,
    product_tag TEXT NOT NULL,
    billing_provider TEXT NOT NULL,
    billing_account_id TEXT,
    snapshot_date TIMESTAMP NOT NULL,
    metric_id TEXT NOT NULL,
    value REAL NOT NULL,
    billed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (org_id) REFERENCES organizations(org_id)
);

-- Indexes for common queries
CREATE INDEX IF NOT EXISTS idx_subscriptions_org ON subscriptions(org_id);
CREATE INDEX IF NOT EXISTS idx_subscriptions_dates ON subscriptions(start_date, end_date);
CREATE INDEX IF NOT EXISTS idx_subscriptions_product ON subscriptions(sku);
CREATE INDEX IF NOT EXISTS idx_subscriptions_billing ON subscriptions(billing_provider, billing_account_id);

CREATE INDEX IF NOT EXISTS idx_usage_events_org ON usage_events(org_id);
CREATE INDEX IF NOT EXISTS idx_usage_events_timestamp ON usage_events(timestamp);
CREATE INDEX IF NOT EXISTS idx_usage_events_product ON usage_events(product_tag);

CREATE INDEX IF NOT EXISTS idx_tally_org_date ON tally_snapshots(org_id, snapshot_date);
CREATE INDEX IF NOT EXISTS idx_tally_product ON tally_snapshots(product_tag);

CREATE INDEX IF NOT EXISTS idx_billable_org ON billable_usage(org_id);
CREATE INDEX IF NOT EXISTS idx_billable_date ON billable_usage(snapshot_date);
