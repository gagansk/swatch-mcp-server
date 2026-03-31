# Swatch MCP Server - Team Setup Guide

This guide will help you set up the Swatch MCP server on your local machine to query subscription data using natural language in Claude Code.

## What This Does

The Swatch MCP server lets you query Red Hat Subscription Watch data using natural language instead of writing SQL. For example:

- "List all organizations"
- "Show subscriptions for org_005"
- "Which organizations are over 80% capacity?"
- "Generate a capacity report for org_001"

**Time savings:** Reduces query time from 15-30 minutes (SQL + manual analysis) to ~5 seconds.

## Prerequisites

- **Python 3.10 or higher** - Check: `python3 --version`
- **Claude Code** - CLI, Desktop app, or VS Code extension
- **pip** - Python package manager

## Step 1: Get the Code

Choose one of these options:

### Option A: Copy from Shared Location

If the project is available on a shared drive or repository:

```bash
# Create project directory
mkdir -p ~/swatch-mcp-server
cd ~/swatch-mcp-server

# Copy these files from the shared location:
# - server.py
# - database.py
# - swatch.db
# - test_server.py
# - requirements.txt
```

### Option B: Request Files

Ask your teammate for these 5 essential files:
1. `server.py` - MCP server implementation
2. `database.py` - Database query layer
3. `swatch.db` - SQLite database with mock data (3.2MB)
4. `test_server.py` - Test/verification script
5. `requirements.txt` - Python dependencies

## Step 2: Install Dependencies

```bash
cd ~/swatch-mcp-server

# Option A: Install from requirements.txt (recommended)
pip install -r requirements.txt

# Option B: Install manually if requirements.txt is not available
# pip install mcp python-dateutil
```

Verify installation:
```bash
pip list | grep mcp
pip list | grep python-dateutil
```

## Step 3: Verify Setup

Test that the server works:

```bash
python3 test_server.py
```

You should see:
```
✓ Database found: swatch.db
✓ All tests passed!
```

If you get errors, check:
- Database file exists: `ls -lh swatch.db`
- Python version is 3.10+: `python3 --version`
- Dependencies installed: `pip list | grep mcp`

## Step 4: Configure Claude Code

You need to tell Claude Code about the MCP server. The configuration depends on which version you're using.

### For Claude Code CLI or Desktop App

1. **Find your config directory:**
   ```bash
   ls ~/.claude/mcp.json
   ```
   If the file doesn't exist, create it:
   ```bash
   mkdir -p ~/.claude
   echo '{"mcpServers": {}}' > ~/.claude/mcp.json
   ```

2. **Edit the config file:**
   ```bash
   # Use your preferred editor
   code ~/.claude/mcp.json    # VS Code
   # or
   nano ~/.claude/mcp.json    # nano
   # or
   vim ~/.claude/mcp.json     # vim
   ```

3. **Add this configuration:**

   **IMPORTANT:** Replace `/PATH/TO/YOUR/SWATCH-MCP-SERVER` with your actual path!

   ```json
   {
     "mcpServers": {
       "swatch": {
         "command": "python3",
         "args": [
           "/PATH/TO/YOUR/SWATCH-MCP-SERVER/server.py"
         ],
         "env": {
           "DATABASE_PATH": "/PATH/TO/YOUR/SWATCH-MCP-SERVER/swatch.db"
         }
       }
     }
   }
   ```

   **Example** (if you put it in your home directory):
   ```json
   {
     "mcpServers": {
       "swatch": {
         "command": "python3",
         "args": [
           "/Users/yourname/swatch-mcp-server/server.py"
         ],
         "env": {
           "DATABASE_PATH": "/Users/yourname/swatch-mcp-server/swatch.db"
         }
       }
     }
   }
   ```

4. **Find your full path:**
   ```bash
   cd ~/swatch-mcp-server
   pwd
   ```
   Copy this path and use it in your config.

### For Claude Code VS Code Extension

1. Open VS Code Settings (Cmd+, on Mac, Ctrl+, on Windows/Linux)
2. Search for "MCP"
3. Add a new MCP server:
   - **Name:** `swatch`
   - **Command:** `python3`
   - **Args:** Full path to `server.py` (e.g., `/Users/yourname/swatch-mcp-server/server.py`)
   - **Environment Variables:**
     - Key: `DATABASE_PATH`
     - Value: Full path to `swatch.db` (e.g., `/Users/yourname/swatch-mcp-server/swatch.db`)

## Step 5: Restart Claude Code

After updating the configuration:

- **CLI:** Just run `claude` in a new terminal
- **Desktop App:** Quit and restart the application
- **VS Code Extension:** Reload window (Cmd+Shift+P → "Reload Window")

## Step 6: Verify It Works

In Claude Code, try this query:

```
List all Swatch organizations
```

You should see a table with 10 organizations (org_001 through org_010).

If it works, try this:

```
Show me the subscription details for org_005
```

You should see 5 subscriptions with product names, billing providers, and dates.

## Troubleshooting

### "MCP server not found" or "Connection failed"

1. Check your `~/.claude/mcp.json` file has the correct paths
2. Make sure you used **absolute paths** (starting with `/Users/...` or `/home/...`)
3. Verify the files exist:
   ```bash
   ls -l /PATH/TO/YOUR/SWATCH-MCP-SERVER/server.py
   ls -l /PATH/TO/YOUR/SWATCH-MCP-SERVER/swatch.db
   ```

### "No such file or directory"

Your paths are wrong. Run this to get the correct path:
```bash
cd ~/swatch-mcp-server
echo "$(pwd)/server.py"
echo "$(pwd)/swatch.db"
```

Copy these exact paths into your `mcp.json`.

### "ModuleNotFoundError: No module named 'mcp'"

Dependencies not installed. Run:
```bash
pip install mcp python-dateutil
```

If using a virtual environment, make sure it's activated first.

### "Database not found"

The `DATABASE_PATH` in your config is wrong. Verify:
```bash
ls -lh ~/swatch-mcp-server/swatch.db
```

Update the `DATABASE_PATH` in your `mcp.json` to match.

### Still having issues?

1. Check Python version: `python3 --version` (must be 3.10+)
2. Run the test script: `python3 test_server.py`
3. Check Claude Code logs for error messages
4. Ask your teammate who shared this guide

## Example Queries to Try

Once it's working, try these queries:

### Basic Queries
```
List all Swatch organizations
Show me all subscriptions for org_001
What products are available?
Which organizations have Azure billing?
```

### Capacity Analysis
```
Generate a capacity report for org_001
Which products are over 80% utilized?
Show me organizations running over capacity
```

### Usage Tracking
```
What was org_003's usage yesterday?
Show me Instance-hours usage for the last 7 days
Compare usage between org_001 and org_002
```

### Billing
```
Show unbilled AWS usage from last week
Calculate total billable usage by provider
Which subscriptions are expiring in 30 days?
```

## Understanding the Demo Data

The database contains:
- **10 organizations** (org_001 through org_010)
- **38 subscriptions** across multiple products
- **1,064 usage events** (last 7 days)
- **9,576 billable usage records** (AWS/Azure)
- **2,100 tally snapshots** (30 days of aggregated data)

### Products
- **RHEL** - Red Hat Enterprise Linux
- **OpenShift Container Platform**
- **ROSA** - OpenShift Dedicated
- **BASILISK** - Demo product
- **RHEL for SAP**

### Billing Providers
- **AWS** - Amazon Web Services
- **Azure** - Microsoft Azure
- **Red Hat** - Direct Red Hat billing

## What's Next?

### For Development
This demo uses SQLite for simplicity. In production, it would connect to the actual Swatch PostgreSQL database with:
- Read-only access
- Authentication/RBAC
- Audit logging
- Connection pooling

### Provide Feedback
After using it, share your thoughts:
- What queries are most valuable?
- What additional tools would help?
- What data is missing?

## Support

- **Test the setup:** `python3 test_server.py`
- **Check your config:** `cat ~/.claude/mcp.json`
- **View logs:** Check Claude Code console for errors
- **Ask for help:** Contact the teammate who shared this with you

---

**Questions?** Try asking Claude: "How does the Swatch MCP server work?" or "What tools are available?"
