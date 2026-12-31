from datetime import datetime, timezone
import pickle

import pandas as pd
from gridfs import GridFS
from statsmodels.tsa.statespace.sarimax import SARIMAX

from src.database import connect_to_mongodb


DATABASE_NAME = "AgentWeatherDB"
SOURCE_COLLECTION = "hourly_observations"
MODEL_COLLECTION = "model_artifacts"
CITY = "Karachi"
MIN_HOURLY_POINTS = 50


def main():
    client = connect_to_mongodb()

    try:
        db = client[DATABASE_NAME]
        collection = db[SOURCE_COLLECTION]

        records = list(
            collection.find(
                {"city": CITY},
                {"_id": 0, "timestamp": 1, "aqi": 1},
            )
        )

        if not records:
            raise ValueError(f"No AQI observations found for {CITY}.")

        df = pd.DataFrame(records)
        df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
        df["aqi"] = pd.to_numeric(df["aqi"], errors="coerce")
        df = df.dropna(subset=["timestamp", "aqi"])
        df = df.sort_values("timestamp").drop_duplicates("timestamp")

        hourly_aqi = (
            df.set_index("timestamp")["aqi"]
            .resample("1h")
            .mean()
            .interpolate(method="time")
            .dropna()
        )

        if len(hourly_aqi) < MIN_HOURLY_POINTS:
            raise ValueError(
                f"Need at least {MIN_HOURLY_POINTS} hourly AQI points; "
                f"found {len(hourly_aqi)}."
            )

        model = SARIMAX(
            hourly_aqi,
            order=(1, 0, 1),
            seasonal_order=(0, 0, 0, 0),
            enforce_stationarity=False,
            enforce_invertibility=False,
        )
        fitted_model = model.fit(disp=False)

        # Verify the fitted model can produce the project's 24-hour forecast.
        forecast = fitted_model.get_forecast(steps=24)
        print("Model fit succeeded; sample 24-hour AQI forecast:")
        print(forecast.predicted_mean.clip(1, 5).head())

        model_bytes = pickle.dumps(
            fitted_model,
            protocol=pickle.HIGHEST_PROTOCOL,
        )

        uploaded_at = datetime.now(timezone.utc)
        filename = f"karachi_aqi_sarimax_{uploaded_at:%Y%m%dT%H%M%SZ}.pkl"

        fs = GridFS(db, collection=MODEL_COLLECTION)
        file_id = fs.put(
            model_bytes,
            filename=filename,
            metadata={
                "city": CITY,
                "model_type": "SARIMAX",
                "order": [1, 0, 1],
                "seasonal_order": [0, 0, 0, 0],
                "trained_through": hourly_aqi.index[-1].isoformat(),
                "uploaded_at": uploaded_at.isoformat(),
                "forecast_horizon_hours": 24,
            },
        )

        print(f"Uploaded fitted model to GridFS.")
        print(f"MongoDB file ID: {file_id}")
        print(f"Filename: {filename}")

    finally:
        client.close()


if __name__ == "__main__":
    main()