
import pandas as pd
import os
import requests
from dotenv import load_dotenv
from pathlib import Path
from datetime import datetime, timezone

# Project and data folder paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Load environment variables
load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("OPENWEATHER_API_KEY")


def get_current_weather(city):
    if not API_KEY:
        raise ValueError("OpenWeather API key is missing!")

    url = "https://api.openweathermap.org/data/2.5/weather"

    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric"
    }

    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()

    return response.json()


def get_air_pollution_history(lat, lon, start, end):
    if not API_KEY:
        raise ValueError("OpenWeather API key is missing!")

    url = "https://api.openweathermap.org/data/2.5/air_pollution/history"

    params = {
        "lat": lat,
        "lon": lon,
        "start": start,
        "end": end,
        "appid": API_KEY
    }

    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()

    return response.json()


def get_current_air_pollution(lat, lon):
    if not API_KEY:
        raise ValueError("OpenWeather API key is missing!")

    url = "https://api.openweathermap.org/data/2.5/air_pollution"

    params = {
        "lat": lat,
        "lon": lon,
        "appid": API_KEY
    }

    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()

    return response.json()

# Run tests and exports only when this file is executed directly
if __name__ == "__main__":

    # Test current weather
    weather_data = get_current_weather("Karachi")

    print("City:", weather_data["name"])
    print("Temperature:", weather_data["main"]["temp"], "°C")
    print("Humidity:", weather_data["main"]["humidity"], "%")
    print("Weather:", weather_data["weather"][0]["description"])
    print("Wind Speed:", weather_data["wind"]["speed"], "m/s")

    # Karachi coordinates
    lat = 24.8607
    lon = 67.0011

    # Historical AQI test: one day
    start_date = datetime(2024, 1, 1, tzinfo=timezone.utc)
    end_date = datetime(2024, 1, 2, tzinfo=timezone.utc)

    start = int(start_date.timestamp())
    end = int(end_date.timestamp())

    aqi_data = get_air_pollution_history(lat, lon, start, end)

    print("\nHistorical AQI Data:")
    print(aqi_data)

    # Convert API response into records
    records = []

    for item in aqi_data["list"]:
        records.append({
            "timestamp": item["dt"],
            "aqi": item["main"]["aqi"],
            "co": item["components"]["co"],
            "no": item["components"]["no"],
            "no2": item["components"]["no2"],
            "o3": item["components"]["o3"],
            "so2": item["components"]["so2"],
            "pm2_5": item["components"]["pm2_5"],
            "pm10": item["components"]["pm10"],
            "nh3": item["components"]["nh3"]
        })

    # Create DataFrame
    df = pd.DataFrame(records)

    if df.empty:
        raise ValueError("No historical AQI records were returned.")

    # Convert timestamps to Pakistan Standard Time
    df["timestamp"] = (
        pd.to_datetime(df["timestamp"], unit="s", utc=True)
        .dt.tz_convert("Asia/Karachi")
        .dt.tz_localize(None)
    )

    # Save CSV
    csv_path = DATA_DIR / "karachi_historical_aqi.csv"
    df.to_csv(csv_path, index=False)

    print("\nCSV file created successfully!")
    print("\nComplete Historical AQI Dataset:")
    print(df.to_string(index=False))
    print("\nTotal Records:", len(df))
    print("\nColumn Names:")
    print(df.columns.tolist())

    # Create readable Excel DataFrame
    readable_df = df.rename(columns={
        "timestamp": "Date and Time (Pakistan Time)",
        "aqi": "AQI Category (1-5)",
        "co": "Carbon Monoxide",
        "no": "Nitric Oxide",
        "no2": "Nitrogen Dioxide",
        "o3": "Ozone",
        "so2": "Sulfur Dioxide",
        "pm2_5": "Fine Particles (PM2.5)",
        "pm10": "Larger Particles (PM10)",
        "nh3": "Ammonia"
    })

    readable_df["Date and Time (Pakistan Time)"] = (
        readable_df["Date and Time (Pakistan Time)"]
        .dt.strftime("%d-%m-%Y %I:%M %p")
    )

    # Save readable Excel
    excel_path = DATA_DIR / "karachi_historical_aqi_readable.xlsx"
    readable_df.to_excel(excel_path, index=False)

    print("\nReadable Excel file created successfully!")

import os
import requests
from dotenv import load_dotenv

def get_weather_forecast(city):
    load_dotenv()

    api_key = os.getenv("OPENWEATHER_API_KEY")

    if not api_key:
        raise ValueError("OPENWEATHER_API_KEY is missing from .env")

    url = "https://api.openweathermap.org/data/2.5/forecast"

    params = {
        "q": city,
        "appid": api_key,
        "units": "metric"
    }

    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()

    return response.json()