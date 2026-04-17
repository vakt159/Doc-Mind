#!/usr/bin/env python3
"""Wait for PostgreSQL to be ready before starting the application."""
import asyncio
import os
import sys
import asyncpg
from time import time

async def wait_for_db(connstring: str, timeout: int = 60, interval: float = 1.0):
    """Connect to database until it's ready or timeout."""
    start = time()
    while True:
        try:
            conn = await asyncpg.connect(connstring)
            await conn.close()
            print("✓ Database is ready!")
            return True
        except Exception as e:
            elapsed = time() - start
            if elapsed > timeout:
                print(f"✗ Database did not become ready within {timeout}s", file=sys.stderr)
                return False
            print(f"⏳ Waiting for database... ({elapsed:.0f}s) - {type(e).__name__}")
            await asyncio.sleep(interval)

if __name__ == "__main__":
    # Extract connection string from environment
    db_host = os.getenv("POSTGRES_HOST", "localhost")
    db_port = int(os.getenv("POSTGRES_DB_PORT", "5432"))
    db_user = os.getenv("POSTGRES_USER", "postgres")
    db_password = os.getenv("POSTGRES_PASSWORD", "postgres")
    db_name = os.getenv("POSTGRES_DB", "documents_db")
    
    connstring = f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
    
    result = asyncio.run(wait_for_db(connstring))
    sys.exit(0 if result else 1)
