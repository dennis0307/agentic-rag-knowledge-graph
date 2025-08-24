"""
Entry point for running the ingestion package as a module.
This allows us to use relative imports while still being able to run the package.
"""

from .ingest import main
import asyncio

if __name__ == "__main__":
    asyncio.run(main())
