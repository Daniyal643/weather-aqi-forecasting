
import pandas as pd

from datetime import datetime, timezone

from weather_api import get_current_weather, get_current_air_pollution
from database import connect_to_mongodb


def collect_hourly_data(city="Karachi"):

    # 1. Fetch current weather
    weather = get_current_weather(city)

    # 2. Extract city coordinates
    lat = weather["coord"]["lat"]
    lon = weather["coord"]["lon"]

    # 3. Fetch current air pollution data
    aqi_data = get_current_air_pollution(lat, lon)
    aqi_record = aqi_data["list"][0]

    aqi = aqi_record["main"]["aqi"]
    pollutants = aqi_record["components"]

    # 4. Create timestamp
    timestamp = datetime.now(timezone.utc)

    # 5. Combine weather and AQI into one record
    record = {
        "city": city,
        "timestamp": timestamp,
        "temperature": weather["main"]["temp"],
        "humidity": weather["main"]["humidity"],
        "aqi": aqi,
        "pm2_5": pollutants["pm2_5"],
        "pm10": pollutants["pm10"],
        "no2": pollutants["no2"],
        "o3": pollutants["o3"],
        "co": pollutants["co"],
        "so2": pollutants["so2"],
        "no": pollutants["no"],
        "nh3": pollutants["nh3"],
        "wind_speed": weather["wind"]["speed"],
        "wind_direction": weather["wind"].get("deg")
    }

    print("\nCombined Weather and AQI Record:")
    print(record)

    # 6. Save the record to MongoDB
    client = connect_to_mongodb()

    try:
        db = client["AgentWeatherDB"]
        collection = db["hourly_observations"]

        collection.create_index(
            [("city", 1), ("timestamp", 1)],
            unique=True
        )

        collection.update_one(
            {
                "city": city,
                "timestamp": timestamp
            },
            {"$set": record},
            upsert=True
        )

        print("\nWeather and AQI record saved to MongoDB!")

    finally:
        client.close()


# 7. Run the collector
if __name__ == "__main__":
    collect_hourly_data("Karachi")

