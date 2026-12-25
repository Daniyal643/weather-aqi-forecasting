
import os
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

# Support both local .env and GitHub Actions secret naming
MONGODB_URI = os.getenv("MONGODB_URI") or os.getenv("MONGO_URI")

if not MONGODB_URI:
    raise ValueError("MongoDB URI is missing. Set MONGODB_URI or MONGO_URI.")


def connect_to_mongodb():
    if not MONGODB_URI:
        raise ValueError(
            "MongoDB URI is missing. Set MONGODB_URI or MONGO_URI."
        )

    client = MongoClient(
        MONGODB_URI,
        serverSelectionTimeoutMS=10000
    )

    client.admin.command("ping")
    print("MongoDB connection successful!")

    return client


if __name__ == "__main__":
    client = connect_to_mongodb()

    try:
        db = client["AgentWeatherDB"]
        collection = db["historical_aqi"]

        test_record = {
            "city": "Karachi",
            "aqi": 5,
            "pm2_5": 120.5,
            "pm10": 180.2,
            "source": "OpenWeather"
        }

        result = collection.insert_one(test_record)

        print("Test record inserted successfully!")
        print("Record ID:", result.inserted_id)

    finally:
        client.close()
