"""Application entry point for the weather dashboard."""

import requests

from ui_formatter import display_weather
from weather_api import get_weather_data


def run_dashboard():
	"""Start the interactive weather dashboard loop."""
	while True:
		city = input("Enter city name (or q to quit): ").strip()

		if city.lower() in {"q", "quit", "exit"}:
			print("Goodbye!")
			break

		if not city:
			print("Please enter a city name.")
			continue

		try:
			weather_data = get_weather_data(city)
			display_weather(weather_data)
		except ValueError as exc:
			print(f"Input/data error: {exc}")
		except requests.HTTPError as exc:
			print(f"API error: {exc}")
		except requests.RequestException as exc:
			print(f"Network error: {exc}")


if __name__ == "__main__":
	run_dashboard()
