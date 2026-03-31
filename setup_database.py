#!/usr/bin/env python3
"""
Setup Swatch demo database.
Creates schema and populates with mock data.
"""

import sqlite3
import sys
import os
from pathlib import Path

def setup_database(db_path: str, regenerate: bool = False):
    """Initialize database with schema and mock data."""

    # Remove existing database if regenerating
    if regenerate and os.path.exists(db_path):
        os.remove(db_path)
        print(f"Removed existing database: {db_path}")

    # Check if database already exists
    if os.path.exists(db_path) and not regenerate:
        print(f"Database already exists: {db_path}")
        print("Use --regenerate flag to recreate")
        return

    # Create database and schema
    print(f"Creating database: {db_path}")
    conn = sqlite3.connect(db_path)

    # Read and execute schema
    schema_path = Path(__file__).parent / "schema.sql"
    with open(schema_path, 'r') as f:
        schema = f.read()

    conn.executescript(schema)
    conn.commit()
    conn.close()

    print("Database schema created successfully")

    # Generate mock data
    print("\nGenerating mock data...")
    from generate_mock_data import generate_all_mock_data
    generate_all_mock_data(db_path)

    # Print summary
    print("\n" + "="*60)
    print("Database setup complete!")
    print("="*60)
    print(f"Database location: {os.path.abspath(db_path)}")
    print("\nNext steps:")
    print("1. Test the MCP server: python test_server.py")
    print("2. Add to Claude Code MCP settings")
    print("3. Start querying with Claude!")

def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description="Setup Swatch demo database")
    parser.add_argument("--db", default="swatch.db", help="Database path")
    parser.add_argument("--regenerate", action="store_true", help="Regenerate database")

    args = parser.parse_args()

    try:
        setup_database(args.db, args.regenerate)
    except Exception as e:
        print(f"Error setting up database: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
