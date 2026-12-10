
from pathlib import Path

import pandas as pd
from pymongo import UpdateOne

from database import connect_to_mongodb


PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = PROJECT_ROOT / "data" / "karachi_historical_aqi_2024.csv"

DATABASE_NAME = "AgentWeatherDB"
COLLECTION_NAME = "historical_aqi"
CITY = "Karachi"


def import_historical_aqi():
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"CSV file not found: {CSV_PATH}")

    df = pd.read_csv(CSV_PATH)

    if df.empty:
        raise ValueError("The historical AQI CSV file is empty.")

    if "timestamp" not in df.columns:
        raise ValueError("The CSV file must contain a timestamp column.")

    df["timestamp"] = pd.to_datetime(
        df["timestamp"], utc=True, errors="coerce"
    )

    df = df.dropna(subset=["timestamp"])

    client = connect_to_mongodb()

    try:
        collection = client[DATABASE_NAME][COLLECTION_NAME]

        collection.create_index(
            [("city", 1), ("timestamp", 1)],
            unique=True
        )

        operations = []

        for record in df.to_dict(orient="records"):
            timestamp = record.pop("timestamp").to_pydatetime()

            document = {
                "city": CITY,
                "timestamp": timestamp,
                "source": "OpenWeather"
            }

            for key, value in record.items():
                document[key] = None if pd.isna(value) else value

            operations.append(
                UpdateOne(
                    {"city": CITY, "timestamp": timestamp},
                    {"$set": document},
                    upsert=True
                )
            )

        result = collection.bulk_write(operations, ordered=False)

        print("Historical AQI import completed!")
        print("CSV records processed:", len(operations))
        print("New records inserted:", result.upserted_count)
        print("Existing records updated:", result.modified_count)
        print("Total records in collection:", collection.count_documents({}))

    finally:
        client.close()


if __name__ == "__main__":
    import_historical_aqi()
