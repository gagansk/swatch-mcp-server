#!/usr/bin/env python3
"""
Swatch MCP Server - Model Context Protocol server for Red Hat Subscription Watch data.
Provides tools, resources, and prompts for querying subscription and usage data.
"""

import os
import sys
import json
import asyncio
from typing import Any
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
    Resource,
    Prompt,
    PromptMessage,
    GetPromptResult,
)

from database import SwatchDatabase

# Get database path from environment or use default
DB_PATH = os.environ.get("DATABASE_PATH", "swatch.db")

# Initialize database
db = SwatchDatabase(DB_PATH)

# Create server instance
app = Server("swatch-server")

# Define tools
@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available MCP tools."""
    return [
        Tool(
            name="query_subscriptions",
            description="Query Red Hat subscriptions by organization, product, billing provider, and date range. Returns subscription details including capacity measurements.",
            inputSchema={
                "type": "object",
                "properties": {
                    "org_id": {
                        "type": "string",
                        "description": "Organization ID (e.g., 'org_001')"
                    },
                    "product_tag": {
                        "type": "string",
                        "description": "Product tag filter (e.g., 'rosa', 'rhel', 'openshift', 'basilisk')"
                    },
                    "billing_provider": {
                        "type": "string",
                        "description": "Billing provider filter (e.g., 'aws', 'azure', 'red hat')"
                    },
                    "start_date": {
                        "type": "string",
                        "description": "Filter subscriptions starting on or after this date (ISO format)"
                    },
                    "end_date": {
                        "type": "string",
                        "description": "Filter subscriptions ending on or before this date (ISO format)"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of results (default: 100)",
                        "default": 100
                    }
                }
            }
        ),
        Tool(
            name="query_usage_data",
            description="Query usage telemetry events for an organization. Returns detailed usage measurements over time.",
            inputSchema={
                "type": "object",
                "properties": {
                    "org_id": {
                        "type": "string",
                        "description": "Organization ID (required)"
                    },
                    "product_tag": {
                        "type": "string",
                        "description": "Product tag filter"
                    },
                    "metric_id": {
                        "type": "string",
                        "description": "Metric ID filter (e.g., 'Cores', 'Instance-hours')"
                    },
                    "start_time": {
                        "type": "string",
                        "description": "Start time for usage data (ISO format)"
                    },
                    "end_time": {
                        "type": "string",
                        "description": "End time for usage data (ISO format)"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of results (default: 1000)",
                        "default": 1000
                    }
                },
                "required": ["org_id"]
            }
        ),
        Tool(
            name="get_capacity_report",
            description="Generate a comprehensive capacity vs usage report for an organization. Shows subscription capacity, recent usage, and utilization percentages by product.",
            inputSchema={
                "type": "object",
                "properties": {
                    "org_id": {
                        "type": "string",
                        "description": "Organization ID (required)"
                    },
                    "product_tag": {
                        "type": "string",
                        "description": "Filter by specific product tag"
                    },
                    "days": {
                        "type": "integer",
                        "description": "Number of days to analyze (default: 7)",
                        "default": 7
                    }
                },
                "required": ["org_id"]
            }
        ),
        Tool(
            name="list_organizations",
            description="List all organizations with subscription and product counts.",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of organizations to return (default: 100)",
                        "default": 100
                    }
                }
            }
        ),
        Tool(
            name="query_billable_usage",
            description="Query billable usage data for cloud providers (AWS/Azure). Shows what has been billed or is pending billing.",
            inputSchema={
                "type": "object",
                "properties": {
                    "org_id": {
                        "type": "string",
                        "description": "Organization ID filter"
                    },
                    "billing_provider": {
                        "type": "string",
                        "description": "Billing provider filter (e.g., 'aws', 'azure')"
                    },
                    "days": {
                        "type": "integer",
                        "description": "Number of days to look back (default: 7)",
                        "default": 7
                    },
                    "unbilled_only": {
                        "type": "boolean",
                        "description": "Show only unbilled usage (default: false)",
                        "default": False
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of results (default: 1000)",
                        "default": 1000
                    }
                }
            }
        ),
    ]

@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls."""

    try:
        if name == "query_subscriptions":
            results = db.query_subscriptions(
                org_id=arguments.get("org_id"),
                product_tag=arguments.get("product_tag"),
                billing_provider=arguments.get("billing_provider"),
                start_date=arguments.get("start_date"),
                end_date=arguments.get("end_date"),
                limit=arguments.get("limit", 100)
            )

            return [TextContent(
                type="text",
                text=json.dumps(results, indent=2)
            )]

        elif name == "query_usage_data":
            results = db.query_usage_data(
                org_id=arguments["org_id"],
                product_tag=arguments.get("product_tag"),
                metric_id=arguments.get("metric_id"),
                start_time=arguments.get("start_time"),
                end_time=arguments.get("end_time"),
                limit=arguments.get("limit", 1000)
            )

            return [TextContent(
                type="text",
                text=json.dumps(results, indent=2)
            )]

        elif name == "get_capacity_report":
            report = db.get_capacity_report(
                org_id=arguments["org_id"],
                product_tag=arguments.get("product_tag"),
                days=arguments.get("days", 7)
            )

            return [TextContent(
                type="text",
                text=json.dumps(report, indent=2)
            )]

        elif name == "list_organizations":
            results = db.list_organizations(
                limit=arguments.get("limit", 100)
            )

            return [TextContent(
                type="text",
                text=json.dumps(results, indent=2)
            )]

        elif name == "query_billable_usage":
            results = db.get_billable_usage(
                org_id=arguments.get("org_id"),
                billing_provider=arguments.get("billing_provider"),
                days=arguments.get("days", 7),
                unbilled_only=arguments.get("unbilled_only", False),
                limit=arguments.get("limit", 1000)
            )

            return [TextContent(
                type="text",
                text=json.dumps(results, indent=2)
            )]

        else:
            raise ValueError(f"Unknown tool: {name}")

    except Exception as e:
        return [TextContent(
            type="text",
            text=f"Error: {str(e)}"
        )]

# Define resources
@app.list_resources()
async def list_resources() -> list[Resource]:
    """List available resources."""
    return [
        Resource(
            uri="swatch://organizations",
            name="All Organizations",
            description="List of all organizations in the system",
            mimeType="application/json"
        ),
    ]

@app.read_resource()
async def read_resource(uri: str) -> str:
    """Read a resource."""

    if uri == "swatch://organizations":
        orgs = db.list_organizations()
        return json.dumps(orgs, indent=2)

    # Dynamic resources
    if uri.startswith("swatch://subscriptions/"):
        org_id = uri.split("/")[-1]
        subs = db.query_subscriptions(org_id=org_id)
        return json.dumps(subs, indent=2)

    elif uri.startswith("swatch://capacity/"):
        org_id = uri.split("/")[-1]
        report = db.get_capacity_report(org_id=org_id)
        return json.dumps(report, indent=2)

    else:
        raise ValueError(f"Unknown resource: {uri}")

# Define prompts
@app.list_prompts()
async def list_prompts() -> list[Prompt]:
    """List available prompts."""
    return [
        Prompt(
            name="capacity_analysis",
            description="Analyze capacity and usage for an organization",
            arguments=[
                {
                    "name": "org_id",
                    "description": "Organization ID to analyze",
                    "required": True
                }
            ]
        ),
        Prompt(
            name="billing_summary",
            description="Generate billing summary for cloud providers",
            arguments=[
                {
                    "name": "days",
                    "description": "Number of days to analyze",
                    "required": False
                }
            ]
        ),
    ]

@app.get_prompt()
async def get_prompt(name: str, arguments: dict[str, str] | None) -> GetPromptResult:
    """Get a specific prompt."""

    if name == "capacity_analysis":
        org_id = arguments.get("org_id") if arguments else None
        if not org_id:
            raise ValueError("org_id is required")

        return GetPromptResult(
            description=f"Capacity analysis for organization {org_id}",
            messages=[
                PromptMessage(
                    role="user",
                    content=TextContent(
                        type="text",
                        text=f"""Please analyze the capacity and usage for organization {org_id}.

1. Get the capacity report for the last 7 days
2. Identify any products that are over 80% utilized
3. Check for any subscriptions expiring in the next 30 days
4. Summarize the findings and provide recommendations"""
                    )
                )
            ]
        )

    elif name == "billing_summary":
        days = int(arguments.get("days", "7")) if arguments else 7

        return GetPromptResult(
            description="Billing summary for cloud providers",
            messages=[
                PromptMessage(
                    role="user",
                    content=TextContent(
                        type="text",
                        text=f"""Please generate a billing summary for the last {days} days:

1. Query billable usage for AWS and Azure
2. Show unbilled usage by organization
3. Calculate total billable amounts by provider
4. Identify any anomalies or issues"""
                    )
                )
            ]
        )

    else:
        raise ValueError(f"Unknown prompt: {name}")

async def main():
    """Main entry point."""
    # Verify database exists
    if not os.path.exists(DB_PATH):
        print(f"Error: Database not found at {DB_PATH}", file=sys.stderr)
        print("Please run: python setup_database.py", file=sys.stderr)
        sys.exit(1)

    # Run server
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
