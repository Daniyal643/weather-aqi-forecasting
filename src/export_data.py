
import pandas as pd
from database import connect_to_mongodb


def export_data():

    client = connect_to_mongodb()

    try:
        db = client["AgentWeatherDB"]
        collection = db["hourly_observations"]

        records = list(collection.find({}, {"_id": 0}))

        if not records:
            print("No data found in MongoDB.")
            return

        df = pd.DataFrame(records)

        df["timestamp"] = pd.to_datetime(
            df["timestamp"], utc=True
        )

        df = df.sort_values("timestamp")

        df.to_csv("data/historical_weather_aqi.csv", index=False)

        print("\nData exported successfully!")
        print(f"Total records: {len(df)}")
        print("File: data/historical_weather_aqi.csv")

    finally:
        client.close()


if __name__ == "__main__":
    export_data()
