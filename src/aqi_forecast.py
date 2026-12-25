
import pandas as pd
from statsmodels.tsa.statespace.sarimax import SARIMAX

from database import connect_to_mongodb


DATABASE_NAME = "AgentWeatherDB"
COLLECTION_NAME = "hourly_observations"


def load_aqi_data():
    client = connect_to_mongodb()

    try:
        db = client[DATABASE_NAME]
        collection = db[COLLECTION_NAME]

        records = list(
            collection.find(
                {"city": "Karachi"},
                {"_id": 0, "timestamp": 1, "aqi": 1}
            )
        )

        df = pd.DataFrame(records)

        if df.empty:
            print("No AQI data found.")
            return None

        df["timestamp"] = pd.to_datetime(
            df["timestamp"], utc=True
        )
        df["aqi"] = pd.to_numeric(
            df["aqi"], errors="coerce"
        )

        df = df.dropna(subset=["timestamp", "aqi"])
        df = df.sort_values("timestamp")
        df = df.drop_duplicates(subset=["timestamp"])

        return df

    finally:
        client.close()


def forecast_aqi():
    df = load_aqi_data()

    if df is None:
        return

    print("\nTotal AQI records:", len(df))

    print("\nLatest records:")
    print(df.tail())

    print("\nTime difference between records:")
    print(df["timestamp"].diff().tail(10))

    print("\nAQI values:")
    print(df["aqi"].value_counts().sort_index())

    print("\nConverting data into hourly intervals...")

    aqi_series = (
        df.set_index("timestamp")["aqi"]
        .resample("1h")
        .mean()
        .interpolate(method="time")
    )

    print("\nHourly AQI data:")
    print(aqi_series.tail(10))

    print("\nTotal hourly records:", len(aqi_series))
    print("\nMissing values:", aqi_series.isna().sum())

    print("\nActual data coverage:")

    print("First timestamp:", df["timestamp"].min())
    print("Last timestamp:", df["timestamp"].max())

    print(
        "Total time span:",
        df["timestamp"].max() - df["timestamp"].min()
    )

    print("\nActual AQI observations:", len(df))

    # Daily AQI collection summary
    print("\nDaily AQI collection:")

    daily_summary = (
        df.groupby(df["timestamp"].dt.date)["aqi"]
        .agg(["count", "mean"])
    )

    print(daily_summary)

    # Check records collected in latest 24 hours
    latest_time = df["timestamp"].max()

    last_24_hours = df[
        df["timestamp"] >= latest_time - pd.Timedelta(hours=24)
    ]

    print("\nRecords in latest 24-hour period:")
    print(len(last_24_hours))

    print("\nAQI data loaded successfully.")


if __name__ == "__main__":
    forecast_aqi()
