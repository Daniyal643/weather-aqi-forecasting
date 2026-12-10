
import os
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

MONGODB_URI = os.getenv("MONGODB_URI")


def connect_to_mongodb():
    if not MONGODB_URI:
        raise ValueError("MONGODB_URI is missing from .env")

    client = MongoClient(
        MONGODB_URI,
        serverSelectionTimeoutMS=10000
    )

    client.admin.command("ping")
    print("MongoDB connection successful!")

    return client

if __name__ == "__main__":
    client = connect_to_mongodb()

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

    client.close()