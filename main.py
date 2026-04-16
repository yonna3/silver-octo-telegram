"""Single-file weather dashboard app."""

import os

import requests
from rich.console import Console
from rich.panel import Panel
from rich.table import Table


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


def should_bring_umbrella(description):
	"""Return True when weather description suggests wet conditions."""
	if not description:
		return False

	umbrella_keywords = (
		"rain",
		"drizzle",
		"shower",
		"thunder",
		"storm",
		"sleet",
	)

	normalized_description = description.strip().lower()
	return any(keyword in normalized_description for keyword in umbrella_keywords)


def get_clothing_recommendation(temp_c, description):
	"""Return clothing advice using temperature and weather condition."""
	normalized_description = (description or "").strip().lower()
	bring_rain_layer = should_bring_umbrella(normalized_description)

	if temp_c <= 5:
		base = "Wear a heavy coat, warm layers, and gloves"
	elif temp_c <= 15:
		base = "Wear a jacket or sweater with long pants"
	elif temp_c <= 24:
		base = "Light layers like a t-shirt with a light jacket should work well"
	else:
		base = "Wear light, breathable clothing"

	if "snow" in normalized_description or "blizzard" in normalized_description:
		return f"{base}; add waterproof boots and a warm hat"

	if bring_rain_layer:
		return f"{base}; bring a rain jacket or umbrella"

	if "wind" in normalized_description or "gust" in normalized_description:
		return f"{base}; add a wind-resistant outer layer"

	return base


def get_weather_theme(description):
	"""Return Rich style settings based on weather condition text."""
	normalized_description = (description or "").strip().lower()

	if any(word in normalized_description for word in ("thunder", "storm")):
		return {
			"title_style": "bold bright_magenta",
			"border_style": "magenta",
			"value_style": "bright_white",
		}

	if any(word in normalized_description for word in ("snow", "blizzard", "sleet")):
		return {
			"title_style": "bold bright_cyan",
			"border_style": "cyan",
			"value_style": "white",
		}

	if any(word in normalized_description for word in ("rain", "drizzle", "shower")):
		return {
			"title_style": "bold bright_blue",
			"border_style": "blue",
			"value_style": "bright_white",
		}

	if any(word in normalized_description for word in ("cloud", "overcast", "mist", "fog")):
		return {
			"title_style": "bold bright_white",
			"border_style": "bright_black",
			"value_style": "white",
		}

	if any(word in normalized_description for word in ("sun", "clear")):
		return {
			"title_style": "bold yellow",
			"border_style": "bright_yellow",
			"value_style": "bright_white",
		}

	return {
		"title_style": "bold bright_blue",
		"border_style": "bright_green",
		"value_style": "white",
	}


def display_weather(weather_data, console=None):
	"""Display weather data in a colorful Rich panel and table."""
	try:
		location = weather_data["location"]
		current = weather_data["current"]
		condition = current["condition"]

		city = location["name"]
		region = location.get("region", "")
		country = location["country"]
		local_time = location["localtime"]

		temp_c = current["temp_c"]
		temp_f = current["temp_f"]
		feelslike_c = current["feelslike_c"]
		humidity = current["humidity"]
		wind_kph = current["wind_kph"]
		description = condition["text"]
	except (KeyError, TypeError) as exc:
		raise ValueError("Invalid weather data payload.") from exc

	location_line = f"{city}, {country}" if not region else f"{city}, {region}, {country}"
	umbrella_advice = "Yes" if should_bring_umbrella(description) else "No"
	clothing_advice = get_clothing_recommendation(temp_c, description)
	theme = get_weather_theme(description)
	weather_console = console or Console()

	table = Table(show_header=False, pad_edge=False, box=None)
	table.add_column("Field", style="bold cyan", no_wrap=True)
	table.add_column("Value", style=theme["value_style"])
	table.add_row("Local time", local_time)
	table.add_row("Condition", description)
	table.add_row("Temperature", f"{temp_c}C ({temp_f}F)")
	table.add_row("Feels like", f"{feelslike_c}C")
	table.add_row("Humidity", f"{humidity}%")
	table.add_row("Wind", f"{wind_kph} kph")
	table.add_row("Bring umbrella", umbrella_advice)
	table.add_row("Clothing", clothing_advice)

	panel = Panel.fit(
		table,
		title=f"[{theme['title_style']}]Weather for {location_line}[/{theme['title_style']}]",
		border_style=theme["border_style"],
	)

	weather_console.print(panel)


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
