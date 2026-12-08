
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


# Test the API connection
if __name__ == "__main__":

    weather_data = get_current_weather("Karachi")

    print("City:", weather_data["name"])
    print("Temperature:", weather_data["main"]["temp"], "°C")
    print("Humidity:", weather_data["main"]["humidity"], "%")
    print("Weather:", weather_data["weather"][0]["description"])
    print("Wind Speed:", weather_data["wind"]["speed"], "m/s")
