"""Weather API client helpers."""

import os

import requests

DEFAULT_API_KEY = os.getenv("WEATHER_API_KEY", "5f5dffb57a1247e395d173717261604")
BASE_URL = "http://api.weatherapi.com/v1/current.json"


def get_weather_data(city, api_key=DEFAULT_API_KEY, base_url=BASE_URL):
    """Fetch current weather data for a city from WeatherAPI."""
    if not city or not city.strip():
        raise ValueError("City name must not be empty.")

    params = {
        "key": api_key,
        "q": city.strip(),
    }

    response = requests.get(base_url, params=params, timeout=10)
    response.raise_for_status()
    return response.json()
