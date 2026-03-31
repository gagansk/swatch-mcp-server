# Swatch MCP Server

> **Query Red Hat Subscription Watch data using natural language**

An MCP (Model Context Protocol) server that provides access to Red Hat Subscription Watch (Swatch) data through Claude Code and other MCP clients.

## 🚀 Quick Start

**New to this project?** See [TEAM_SETUP.md](TEAM_SETUP.md) for step-by-step installation instructions.

**Want to see it in action?** Check out [DEMO.md](DEMO.md) for example queries and use cases.

## Overview

This MCP server exposes subscription, usage, and capacity data from a Swatch-like database, allowing natural language queries through Claude Code and other MCP-compatible tools.

### Why Use This?

- ⚡ **Fast:** Reduces query time from 15-30 minutes (SQL + manual analysis) to ~5 seconds
- 🗣️ **Natural Language:** No SQL knowledge required - just ask questions
- 🎯 **Accurate:** Eliminates manual calculation errors
- 📊 **Comprehensive:** Query subscriptions, usage, capacity, and billing data

## Features

### Tools
- `query_subscriptions` - Query subscriptions by org, product, billing provider, date range
- `query_usage_data` - Query usage metrics over time
- `query_contracts` - Query contract details
- `get_capacity_report` - Get capacity vs usage analysis
- `list_organizations` - List all organizations

### Resources
- `swatch://subscriptions/{org_id}` - Browse subscriptions for an organization
- `swatch://usage/{org_id}/{product}` - View usage data
- `swatch://capacity/{org_id}` - View capacity overview

### Prompts
- Generate usage reports
- Find capacity issues
- Compare cloud provider billing

## Setup

### Prerequisites
- Python 3.10+
- pip

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Initialize database with mock data
python setup_database.py

# Test the server
python test_server.py
```

### Configuration

Add to your Claude Code MCP settings (`~/.claude/mcp.json`):

```json
{
  "mcpServers": {
    "swatch": {
      "command": "python3",
      "args": [
        "/absolute/path/to/swatch-mcp-server/server.py"
      ],
      "env": {
        "DATABASE_PATH": "/absolute/path/to/swatch-mcp-server/swatch.db"
      }
    }
  }
}
```

**Note:** Replace `/absolute/path/to/swatch-mcp-server` with your actual path. See [TEAM_SETUP.md](TEAM_SETUP.md) for detailed configuration instructions.

## Database

The demo uses SQLite with mock data representing:
- 10 organizations
- Multiple products (RHEL, OpenShift, ROSA, BASILISK)
- 6 months of usage history
- Various billing providers (AWS, Azure, Red Hat)

**Note:** Production Swatch uses PostgreSQL. This demo uses SQLite for portability.

## Example Queries

Once configured in Claude Code, you can ask:

- "Show me all ROSA subscriptions for org_123 that are over 80% capacity"
- "Which organizations have AWS billing enabled but no usage in the last week?"
- "Generate a capacity forecast report for organization org_456"
- "Find subscriptions expiring in the next 30 days"
- "Compare Azure vs AWS usage across all orgs"

## 📚 Documentation

- **[TEAM_SETUP.md](TEAM_SETUP.md)** - Complete setup guide for teammates
- **[QUICKSTART.md](QUICKSTART.md)** - Quick 5-minute setup
- **[DEMO.md](DEMO.md)** - Example queries and use cases
- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - Complete project details

## Architecture

```
swatch-mcp-server/
├── server.py              # MCP server implementation
├── database.py            # Database connection and queries
├── schema.sql             # SQLite schema
├── setup_database.py      # Database initialization
├── generate_mock_data.py  # Mock data generator
├── test_server.py         # Server tests
├── requirements.txt       # Python dependencies
├── swatch.db              # SQLite database (generated)
└── docs/
    ├── TEAM_SETUP.md      # Team setup guide
    ├── QUICKSTART.md      # Quick start
    ├── DEMO.md            # Demo scenarios
    └── PROJECT_SUMMARY.md # Project details
```

## Development

### Running Tests
```bash
python test_server.py
```

### Regenerating Mock Data
```bash
python setup_database.py --regenerate
```

## Production Deployment

For production use with actual Swatch PostgreSQL database:

1. Update `database.py` to use PostgreSQL connection
2. Add authentication/authorization
3. Add audit logging
4. Configure read-only database access
5. Deploy behind appropriate security controls

## Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

This project is licensed under the GNU General Public License v3.0 - see the [LICENSE](LICENSE) file for details.

## Related Projects

- [rhsm-subscriptions](https://github.com/RedHatInsights/rhsm-subscriptions) - Red Hat Subscription Watch (production system)
- [MCP Protocol](https://modelcontextprotocol.io/) - Model Context Protocol specification

## Support

- **Issues:** Report bugs or request features via GitHub Issues
- **Questions:** Check [TEAM_SETUP.md](TEAM_SETUP.md) and [DEMO.md](DEMO.md) first
- **Contributing:** See [CONTRIBUTING.md](CONTRIBUTING.md)

---

**Note:** This is a demo/POC project. For production use, additional security, authentication, and monitoring would be required.
