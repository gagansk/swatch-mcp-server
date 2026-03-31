# Quick Start Guide

Get the Swatch MCP server running in 5 minutes!

## Prerequisites

- Python 3.10 or higher
- Claude Code (CLI, Desktop, or VS Code extension)

## Installation

### 1. Install Python Dependencies

```bash
cd ~/Desktop/projects/Swatch/swatch-mcp-server
pip install mcp python-dateutil
```

### 2. Verify Database Setup

The database should already be created. Verify it exists:

```bash
python test_server.py
```

You should see:
```
✓ Database found: swatch.db
✓ All tests passed!
```

## Configure Claude Code

### Option 1: CLI/Desktop App

Edit `~/.claude/mcp.json`:

```json
{
  "mcpServers": {
    "swatch": {
      "command": "python3",
      "args": [
        "/Users/gakumar/Desktop/projects/Swatch/swatch-mcp-server/server.py"
      ],
      "env": {
        "DATABASE_PATH": "/Users/gakumar/Desktop/projects/Swatch/swatch-mcp-server/swatch.db"
      }
    }
  }
}
```

### Option 2: VS Code Extension

1. Open VS Code Settings
2. Search for "MCP"
3. Add server configuration:
   - Name: `swatch`
   - Command: `python3`
   - Args: Path to `server.py`
   - Environment: `DATABASE_PATH` = path to `swatch.db`

## Restart Claude Code

After adding the MCP configuration:
- **CLI:** Just run `claude` again
- **Desktop:** Restart the app
- **VS Code:** Reload window (Cmd+Shift+P → "Reload Window")

## Verify Connection

In Claude Code, try:

```
Can you list the available Swatch organizations?
```

Claude should call the `list_organizations` tool and show you the 10 demo organizations.

## Try These Example Queries

### Basic Queries

```
Show me all subscriptions for org_001
```

```
What OpenShift products do we have?
```

```
List organizations with more than 3 subscriptions
```

### Capacity Analysis

```
Generate a capacity report for org_001
```

```
Which products are over 80% utilized for org_002?
```

```
Show me capacity trends for ROSA across all orgs
```

### Usage Tracking

```
What was org_003's usage yesterday?
```

```
Show me Instance-hours usage for the last 7 days
```

```
Compare usage between org_001 and org_002
```

### Billing

```
Show unbilled AWS usage from last week
```

```
Which organizations have Azure billing?
```

```
Calculate total billable usage by provider
```

### Complex Scenarios

```
Find all organizations with subscriptions expiring in 30 days
```

```
Identify organizations running over capacity
```

```
Generate a health report for org_005 including subscriptions, capacity, and billing
```

## Troubleshooting

### MCP server not connecting

1. Check that `server.py` path is correct
2. Verify `python3` is in your PATH
3. Check Claude Code logs

### No data returned

1. Verify database exists: `ls -l swatch.db`
2. Run tests: `python test_server.py`
3. Check query parameters (e.g., org_id exists)

### Errors when querying

1. Check that MCP package is installed: `pip list | grep mcp`
2. Verify Python version: `python3 --version` (should be 3.10+)
3. Check server logs

## Understanding the Data

### Organizations
- **org_001** through **org_010**
- Each has 2-5 subscriptions
- Mix of products and billing providers

### Products
- **rosa** - OpenShift Dedicated (ROSA)
- **rhel** - Red Hat Enterprise Linux
- **openshift** - OpenShift Container Platform
- **basilisk** - Demo/testing product
- **rhel-sap** - RHEL for SAP

### Billing Providers
- **aws** - Amazon Web Services
- **azure** - Microsoft Azure
- **red hat** - Direct Red Hat billing

### Time Ranges
- **Usage events:** Last 7 days (6-hour intervals)
- **Tally snapshots:** Last 30 days (daily)
- **Billable usage:** Last 7 days (hourly)
- **Subscriptions:** Various start dates over last 18 months

## What's Available

### Tools (5)
1. `query_subscriptions` - Search subscriptions
2. `query_usage_data` - Get usage events
3. `get_capacity_report` - Capacity analysis
4. `list_organizations` - List all orgs
5. `query_billable_usage` - Billing data

### Resources (1+)
- `swatch://organizations` - All organizations
- `swatch://subscriptions/{org_id}` - Org subscriptions
- `swatch://capacity/{org_id}` - Org capacity

### Prompts (2)
- `capacity_analysis` - Analyze org capacity
- `billing_summary` - Generate billing summary

## Next Steps

### Explore the Data
Try different queries to understand what's available

### Compare with Production
Think about how this would work with real Swatch data

### Provide Feedback
What queries would be most valuable?
What additional tools would help?

### Extend the Server
Add new tools for:
- Contract management
- Offering details
- Subscription lifecycle
- Export/reporting

## Production Deployment

When ready to connect to real Swatch:

1. **Update database.py**
   ```python
   # Change from SQLite to PostgreSQL
   import psycopg2
   conn = psycopg2.connect(
       host=os.environ['DB_HOST'],
       database=os.environ['DB_NAME'],
       user=os.environ['DB_USER'],
       password=os.environ['DB_PASSWORD']
   )
   ```

2. **Add authentication**
   - Validate user identity
   - Check RBAC permissions
   - Log all queries

3. **Configure for production**
   - Read-only database user
   - Connection pooling
   - Query timeouts
   - Error handling

4. **Deploy securely**
   - Internal network only
   - Audit logging
   - Rate limiting
   - Monitor usage

## Support

For issues or questions:
- Check the README.md
- Review DEMO.md for examples
- Run `python test_server.py`
- Check Claude Code logs

---

**Ready?** Start asking questions about Swatch subscriptions!
