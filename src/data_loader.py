
import pandas as pd
from database import connect_to_mongodb


def load_weather_aqi_data(city="Karachi"):

    client = connect_to_mongodb()

    try:
        db = client["AgentWeatherDB"]
        collection = db["hourly_observations"]

        records = list(
            collection.find(
                {"city": city},
                {"_id": 0}
            )
        )

        if not records:
            print("No records found in MongoDB.")
            return pd.DataFrame()

        df = pd.DataFrame(records)

        # Convert timestamp into datetime
        df["timestamp"] = pd.to_datetime(
            df["timestamp"],
            utc=True
        )

        # Sort records chronologically
        df = df.sort_values("timestamp").reset_index(drop=True)

        print("\nMongoDB Data Loaded Successfully!")
        print(f"City: {city}")
        print(f"Total records: {len(df)}")
        print(f"Total columns: {len(df.columns)}")

        return df

    finally:
        client.close()


if __name__ == "__main__":
    df = load_weather_aqi_data()

    if not df.empty:
        print("\nLatest 5 observations:")
        print(df.tail())
