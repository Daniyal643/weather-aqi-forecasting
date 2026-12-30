
import pandas as pd
from statsmodels.tsa.statespace.sarimax import SARIMAX

from src.database import connect_to_mongodb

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


def generate_aqi_forecast(hours=24):
    df = load_aqi_data()

    if df is None or df.empty:
        raise ValueError("No AQI data available in MongoDB.")

    aqi_series = (
        df.set_index("timestamp")["aqi"]
        .resample("1h")
        .mean()
        .interpolate(method="time")
        .dropna()
    )

    if len(aqi_series) < 50:
        raise ValueError("Not enough hourly AQI data for SARIMAX.")

    model = SARIMAX(
        aqi_series,
        order=(1, 0, 1),
        seasonal_order=(0, 0, 0, 0),
        enforce_stationarity=False,
        enforce_invertibility=False,
    )

    model_result = model.fit(disp=False)

    forecast_result = model_result.get_forecast(steps=hours)

    future_timestamps = pd.date_range(
        start=aqi_series.index[-1] + pd.Timedelta(hours=1),
        periods=hours,
        freq="1h",
    )

    forecast_df = pd.DataFrame({
        "timestamp": future_timestamps,
        "predicted_aqi": forecast_result.predicted_mean.values,
    })

    forecast_df["predicted_aqi"] = forecast_df["predicted_aqi"].clip(1, 5)

    return forecast_df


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


    # -----------------------------------------
    # SARIMAX: Next 24-Hour AQI Forecast
    # -----------------------------------------

    print("\nTraining SARIMAX model...")

    aqi_series = aqi_series.dropna()

    if len(aqi_series) < 50:
        print("Not enough hourly AQI data for forecasting.")
        return

    model = SARIMAX(
        aqi_series,
        order=(1, 0, 1),
        seasonal_order=(0, 0, 0, 0),
        enforce_stationarity=False,
        enforce_invertibility=False
    )

    model_result = model.fit(disp=False)

    print("\nSARIMAX model trained successfully.")

    # Generate forecast for next 24 hours
    forecast_result = model_result.get_forecast(steps=24)

    forecast_values = forecast_result.predicted_mean

    # Create future timestamps
    last_timestamp = aqi_series.index[-1]

    future_timestamps = pd.date_range(
        start=last_timestamp + pd.Timedelta(hours=1),
        periods=24,
        freq="1h"
    )

    # Prepare forecast dataframe
    forecast_df = pd.DataFrame({
        "timestamp": future_timestamps,
        "predicted_aqi": forecast_values.values
    })

    # AQI scale used by OpenWeather: 1 to 5
    forecast_df["predicted_aqi"] = (
        forecast_df["predicted_aqi"].clip(1, 5)
    )

    print("\n========== NEXT 24-HOUR AQI FORECAST ==========")

    print(forecast_df.to_string(index=False))

    print("\n24-hour AQI forecast generated successfully.")


if __name__ == "__main__":
    forecast_aqi()
