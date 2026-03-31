# Swatch MCP Server Demo Guide

This guide demonstrates the capabilities of the Swatch MCP server and shows how it enables natural language queries of subscription and usage data.

## Demo Setup

The demo database contains:
- **10 organizations** (org_001 through org_010)
- **7 product offerings** (RHEL, OpenShift, ROSA, BASILISK, RHEL for SAP)
- **38+ subscriptions** across organizations
- **1000+ usage events** from the last 7 days
- **9500+ billable usage records** for AWS/Azure
- **2100+ tally snapshots** (aggregated daily usage)

## Example Queries

Once the MCP server is configured in Claude Code, you can ask natural language questions:

### Basic Queries

**"List all organizations in the system"**
- Uses: `list_organizations` tool
- Shows organization names, IDs, subscription counts

**"Show me all subscriptions for org_001"**
- Uses: `query_subscriptions` tool with org_id filter
- Returns subscription details, capacity, billing info

**"What OpenShift subscriptions do we have?"**
- Uses: `query_subscriptions` with product_tag="openshift"
- Shows all OpenShift-related subscriptions across all orgs

### Capacity Analysis

**"Generate a capacity report for org_001"**
- Uses: `get_capacity_report` tool
- Shows:
  - Subscription capacity by product
  - Recent usage (last 7 days)
  - Utilization percentages
  - Peak vs average usage

**"Which organizations have subscriptions over 80% capacity?"**
- Uses: `list_organizations` + `get_capacity_report` for each org
- Identifies capacity issues
- Great for proactive monitoring

**"Show me ROSA capacity and usage for the last 30 days"**
- Uses: `get_capacity_report` with product_tag="rosa" and days=30
- Analyzes trends over time

### Usage Tracking

**"What was the usage for org_002 yesterday?"**
- Uses: `query_usage_data` with time filters
- Shows detailed telemetry events
- Metric-by-metric breakdown

**"Show me all Instance-hours usage across all organizations"**
- Uses: `query_usage_data` with metric_id="Instance-hours"
- Aggregates usage across orgs
- Useful for total consumption tracking

### Billing Queries

**"Show unbilled AWS usage from the last week"**
- Uses: `query_billable_usage` with billing_provider="aws", unbilled_only=true
- Identifies pending charges
- Critical for billing reconciliation

**"Compare Azure vs AWS billing for all organizations"**
- Uses: `query_billable_usage` for both providers
- Aggregates and compares
- Supports multi-cloud cost analysis

**"Which organizations have billable usage but no recent activity?"**
- Combines: `query_billable_usage` + `query_usage_data`
- Identifies anomalies
- Useful for fraud detection or config issues

### Advanced Scenarios

**"Find subscriptions expiring in the next 30 days"**
```
Uses: query_subscriptions with date filters
Can set up renewal reminders
```

**"Show me organizations with AWS billing enabled but zero usage"**
```
Combines multiple tools
Identifies waste or misconfiguration
```

**"Generate a complete health report for org_005"**
```
Uses:
- query_subscriptions (check active subs)
- get_capacity_report (check utilization)
- query_billable_usage (check billing status)
- query_usage_data (check recent activity)

Provides comprehensive org overview
```

## Demo Scenarios

### Scenario 1: Capacity Planning

**Goal:** Identify which organizations need subscription upgrades

**Query:** "Analyze capacity across all organizations and tell me which ones are running above 80% utilization"

**What happens:**
1. Claude calls `list_organizations`
2. For each org, calls `get_capacity_report`
3. Analyzes utilization percentages
4. Identifies orgs needing attention
5. Provides ranked list with recommendations

### Scenario 2: Billing Reconciliation

**Goal:** Verify all AWS usage has been billed

**Query:** "Show me all unbilled AWS usage from the last 7 days and calculate the total"

**What happens:**
1. Claude calls `query_billable_usage` with filters
2. Aggregates unbilled records
3. Groups by org and product
4. Calculates totals
5. Highlights any issues

### Scenario 3: Usage Investigation

**Goal:** Understand why org_003's bill increased

**Query:** "Compare org_003's usage this week vs last week and explain the difference"

**What happens:**
1. Calls `query_usage_data` for current week
2. Calls `query_usage_data` for previous week
3. Compares metrics
4. Identifies growth areas
5. Provides detailed breakdown

### Scenario 4: Compliance Audit

**Goal:** Generate compliance report for specific product

**Query:** "Generate a complete audit report for all ROSA subscriptions including capacity, usage, and billing"

**What happens:**
1. Calls `query_subscriptions` for ROSA
2. For each subscription, gets capacity details
3. Retrieves usage history
4. Checks billing records
5. Generates comprehensive audit trail

## Value Demonstration

### Before MCP Server

To answer "Which orgs are over 80% capacity?":

```sql
-- Multiple complex SQL queries
SELECT s.org_id, ...
FROM subscriptions s
JOIN subscription_measurements sm ...
WHERE ...
GROUP BY ...

-- Then query usage
SELECT ...
FROM tally_snapshots ...

-- Manual calculations
-- Manual aggregation
-- Copy/paste to spreadsheet
```

**Time:** 15-30 minutes of SQL + manual work

### After MCP Server

"Which organizations are over 80% capacity?"

**Time:** 5 seconds

Claude automatically:
- Queries all organizations
- Checks capacity reports
- Calculates utilization
- Identifies issues
- Formats results

## Technical Capabilities Demonstrated

### 1. **Multi-Step Reasoning**
Claude can chain multiple tool calls to answer complex questions

### 2. **Data Aggregation**
Automatic aggregation across orgs, products, time periods

### 3. **Anomaly Detection**
Can identify unusual patterns without explicit programming

### 4. **Natural Language Interface**
Business users can query without SQL knowledge

### 5. **Contextual Understanding**
Understands subscription lifecycle, billing cycles, capacity concepts

## Integration with Actual Swatch

This demo uses SQLite for portability, but the production version would:

1. **Connect to PostgreSQL**
   - Update `database.py` connection string
   - Use same query patterns

2. **Add Authentication**
   - RBAC integration
   - Audit logging
   - User context in queries

3. **Real-time Data**
   - Query live subscription data
   - Current usage from Prometheus
   - Live billing status

4. **Extended Tools**
   - Contract management
   - Offering queries
   - Subscription sync status
   - Export capabilities

5. **Production Hardening**
   - Read-only access
   - Query timeouts
   - Rate limiting
   - Error handling

## Performance Considerations

Current demo:
- All queries < 100ms
- Database size: ~5MB
- No connection pooling needed

Production:
- Would need connection pooling
- Query optimization for large datasets
- Caching for frequently accessed data
- Pagination for large result sets

## Next Steps

### Immediate (Demo)
1. ✅ Database created with rich mock data
2. ✅ MCP server implemented
3. ✅ All tools functional
4. 📋 Add to Claude Code and test queries

### Short-term (POC)
1. Connect to actual Swatch database (read-only)
2. Add authentication layer
3. Test with real data
4. Gather user feedback

### Long-term (Production)
1. Full RBAC integration
2. Audit logging
3. Performance optimization
4. Additional tools for contracts, offerings
5. Integration with other Red Hat systems

## Measuring Success

The MCP server succeeds if it:

✅ **Reduces time** to answer subscription questions (30min → 30sec)
✅ **Increases accessibility** (non-SQL users can query)
✅ **Improves accuracy** (consistent queries, less manual error)
✅ **Enables insights** (complex analysis becomes trivial)
✅ **Scales knowledge** (junior team members can answer senior questions)

---

Ready to see it in action? Add the server to Claude Code and start asking questions!
