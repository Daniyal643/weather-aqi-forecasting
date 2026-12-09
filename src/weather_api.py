
import pandas as pd
import os
import requests
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Read OpenWeather API key
API_KEY = os.getenv("OPENWEATHER_API_KEY")


def get_current_weather(city):

    # Check whether API key exists
    if not API_KEY:
        raise ValueError("OpenWeather API key is missing!")

    # OpenWeather current weather API URL
    url = "https://api.openweathermap.org/data/2.5/weather"

    # Parameters sent to OpenWeather
    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric"
    }

    # Send request to OpenWeather
    response = requests.get(url, params=params, timeout=20)

    # Check for errors
    response.raise_for_status()

    # Convert response into Python dictionary
    return response.json()

def get_air_pollution_history(lat, lon, start, end):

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

# Test the API connection
if __name__ == "__main__":

    weather_data = get_current_weather("Karachi")

    print("City:", weather_data["name"])
    print("Temperature:", weather_data["main"]["temp"], "°C")
    print("Humidity:", weather_data["main"]["humidity"], "%")
    print("Weather:", weather_data["weather"][0]["description"])
    print("Wind Speed:", weather_data["wind"]["speed"], "m/s")

from datetime import datetime, timezone

# Karachi coordinates
lat = 24.8607
lon = 67.0011

# Test one day of historical AQI data
start_date = datetime(2024, 1, 1, tzinfo=timezone.utc)
end_date = datetime(2024, 1, 2, tzinfo=timezone.utc)

start = int(start_date.timestamp())
end = int(end_date.timestamp())

aqi_data = get_air_pollution_history(lat, lon, start, end)

print("Historical AQI Data:")
print(aqi_data)

# Convert historical AQI data into a table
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

# Convert Unix timestamps to Pakistan Standard Time (UTC+5)
df["timestamp"] = (
    pd.to_datetime(df["timestamp"], unit="s", utc=True)
    .dt.tz_convert("Asia/Karachi")
    .dt.tz_localize(None)
)
# Save CSV file
df.to_csv("data/karachi_historical_aqi.csv", index=False)

print("\nCSV file created successfully!")
print("\nComplete Historical AQI Dataset:")
print(df.to_string(index=False))

print("\nTotal Records:", len(df))
print("\nColumn Names:")
print(df.columns.tolist())

df.to_csv("data/karachi_historical_aqi.csv", index=False)
readable_df = df.rename(columns={
    "timestamp": "Date and Time (UTC)",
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

readable_df["Date and Time (Pakistan Time)"] = readable_df.pop(
    "Date and Time (UTC)"
)

readable_df["Date and Time (Pakistan Time)"] = pd.to_datetime(
    readable_df["Date and Time (Pakistan Time)"]
).dt.strftime("%d-%m-%Y %I:%M %p")

readable_df.to_excel(
    "data/karachi_historical_aqi_readable.xlsx",
    index=False
)

print("Readable Excel file created successfully!")