
import requests

from weather_api import (
    get_current_weather,
    get_current_air_pollution
)

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2:3b"

# Karachi coordinates
LAT = 24.8607
LON = 67.0011


def get_live_weather_data(city):

    weather = get_current_weather(city)
    pollution = get_current_air_pollution(LAT, LON)

    aqi = pollution["list"][0]["main"]["aqi"]

    weather_data = {
        "city": weather["name"],
        "temperature": f'{weather["main"]["temp"]} °C',
        "humidity": f'{weather["main"]["humidity"]} %',
        "weather": weather["weather"][0]["description"],
        "wind_speed": f'{weather["wind"]["speed"]} m/s',
        "aqi": aqi,
        "aqi_category": {
            1: "Good",
            2: "Fair",
            3: "Moderate",
            4: "Poor",
            5: "Very Poor"
        }[aqi],
        "pollutants": pollution["list"][0]["components"]
    }

    return weather_data



def generate_weather_report(weather_data):

    prompt = f"""
You are AgentWeather, a professional meteorological reporting assistant.

LIVE DATA:
{weather_data}

Create a professional weather and air-quality report.

Use this exact structure:

AGENTWEATHER
LIVE WEATHER & AIR QUALITY REPORT

1. WEATHER OVERVIEW
- City
- Temperature
- Weather condition
- Humidity
- Wind speed

2. AIR QUALITY ANALYSIS
- AQI value
- AQI category

3. POLLUTANT OBSERVATIONS
List the supplied pollutant values:
CO, NO, NO2, O3, SO2, PM2.5, PM10, NH3.

4.SUMMARY
Write a short, objective summary of the supplied conditions.

STRICT RULES:
- Preserve all numerical values and units exactly.
- Use the supplied Python AQI category without changing it.
- AQI 3 means Moderate, not Good.
- Do not invent measurements or missing information.
- Do not provide medical advice or safety recommendations.
- Do not predict future weather or air quality.
- Do not invent pollution sources or environmental explanations.
- Keep the language formal, clear and concise.

Make the report suitable for a professional project demonstration.
"""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    return response.json()["response"]



if __name__ == "__main__":

    live_data = get_live_weather_data("Karachi")

    print("\n===== LIVE OPENWEATHER DATA =====\n")
    print(live_data)

    report = generate_weather_report(live_data)

    print("\n===== AGENTWEATHER AI REPORT =====\n")
    print(report)
