
import os
import requests
import pandas as pd

from pathlib import Path
from dotenv import load_dotenv

# Project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Load API key from .env
load_dotenv(BASE_DIR / ".env")
API_KEY = os.getenv("OPENWEATHER_API_KEY")

if not API_KEY:
    raise ValueError("OpenWeather API key not found in .env file")

# Karachi coordinates
URL = "https://api.openweathermap.org/data/2.5/weather"

PARAMS = {
    "lat": 24.8607,
    "lon": 67.0011,
    "appid": API_KEY,
    "units": "metric"
}

# CSV file location
FILE_PATH = BASE_DIR / "notebooks" / "karachi_weather_history.csv"


def collect_weather():

    response = requests.get(URL, params=PARAMS, timeout=30)
    response.raise_for_status()

    weather = response.json()

    record = {
        "collection_time": pd.Timestamp.now(tz="UTC"),
        "observation_time": pd.to_datetime(
            weather["dt"], unit="s", utc=True
        ),
        "temperature": weather["main"]["temp"],
        "humidity": weather["main"]["humidity"],
        "pressure": weather["main"]["pressure"],
        "wind_speed": weather["wind"]["speed"],
        "wind_direction": weather["wind"].get("deg"),
        "clouds": weather["clouds"]["all"]
    }

    new_record = pd.DataFrame([record])

    FILE_PATH.parent.mkdir(parents=True, exist_ok=True)

    if FILE_PATH.exists():
        history = pd.read_csv(FILE_PATH)
        history = pd.concat([history, new_record], ignore_index=True)
    else:
        history = new_record

    history.to_csv(FILE_PATH, index=False)

    print("Weather snapshot saved successfully!")
    print("City: Karachi")
    print("Temperature:", record["temperature"], "°C")
    print("Humidity:", record["humidity"], "%")
    print("Total records:", len(history))


if __name__ == "__main__":
    collect_weather()
