"""Run the configured caller-data retention cleanup once."""
import asyncio

from app.services.retention_service import delete_expired_call_data


if __name__ == "__main__":
    removed = asyncio.run(delete_expired_call_data())
    print(f"Removed {removed} expired call records.")
