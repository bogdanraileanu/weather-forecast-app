from datetime import datetime, timezone
from typing import Any, Callable, Dict, List
from fastapi import HTTPException
from pydantic_settings import BaseSettings, SettingsConfigDict
import httpx
import logging

# Configuration management with Pydantic
class Settings(BaseSettings):
    weather_api_key: str
    base_url: str = "https://api.openweathermap.org/data/2.5/forecast"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()

# Custom asynchronous context manager for httpx.AsyncClient
class AsyncHTTPClient:
    def __init__(self, *args: Any, **kargs: Any):
        self.client = httpx.AsyncClient(*args, **kargs)

    async def __aenter__(self):
        return self.client

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()

# Function for parameters validation
def validate_parameters(unit: str, days: int, endpoint: str) -> None:
    if unit.upper() not in {"C", "F"}:
        raise HTTPException(status_code=400, detail="Invalid unit parameter (must be either 'C' or 'F')")
    if not 1 <= days <= 5:
        raise HTTPException(status_code=400, detail="Invalid days parameter (must be between 1 and 5)")
    if endpoint not in {"temperature", "rain"}:
        raise HTTPException(status_code=400, detail="Invalid endpoint (must be either 'temperature' or 'rain)")

# Handlers for different weather parameters
def handle_temperature(day_items: List[Dict[str, Any]], city: str, days: int, unit: str) -> Dict[str, str]:
    temps = [item["main"]["temp"] for item in day_items if "main" in item and "temp" in item["main"]]
    min_temps = [item["main"]["temp_min"] for item in day_items if "main" in item and "temp_min" in item["main"]]
    max_temps = [item["main"]["temp_max"] for item in day_items if "main" in item and "temp_max" in item["main"]]

    if not temps:
        raise HTTPException(status_code=404, detail=f"Temperature data for day {days} is not available.")

    avg_temp = round(sum(temps) / len(temps), 1)
    min_temp = round(min(min_temps), 1) if min_temps else "N/A"
    max_temp = round(max(max_temps), 1) if max_temps else "N/A"

    return {
        "message": f"The average temperature in {city} in {days} days will be {avg_temp}°{unit.upper()}. The minimum temperature will be {min_temp}°{unit.upper()} and the maximum {max_temp}°{unit.upper()}."
    }

def handle_rain(day_items: List[Dict[str, Any]], city: str, days: int) -> Dict[str, str]:
    total_rain_mm = sum(float(item.get("rain", {}).get("3h", 0.0)) for item in day_items)
    rain_message = "is going to rain" if total_rain_mm > 0 else "is not going to rain"
    return {
        "message": f"It {rain_message} in {city} in {days} days."
    }

parameter_handlers: Dict[str, Callable[..., Dict[str, str]]] = {
    "temperature": lambda items, city, days, unit: handle_temperature(items, city, days, unit),
    "rain": lambda items, city, days, _: handle_rain(items, city, days),

}

# Utility function to group 3-hour forecast items by day
def _group_by_day(items: List[Dict[str, Any]]) -> List[List[Dict[str, Any]]]:
    grouped: Dict[str, List[Dict[str, Any]]] = {}
    for item in items:
        dt_txt = item.get("dt_txt")
        if dt_txt:
            day_key = dt_txt.split(" ")[0]
        else:
            day_key = datetime.fromtimestamp(item["dt"], tz=timezone.utc).strftime("%Y-%m-%d")
        grouped.setdefault(day_key, []).append(item)
    return list(grouped.values())

# Asynchronous function to fetch weather data
async def get_weather(city: str, days: int, endpoint: str, unit: str = "C") -> Dict[str, str]:
    validate_parameters(unit, days, endpoint)

    own_units = "metric" if unit.upper() == "C" else "imperial"
    params = {"appid": settings.weather_api_key, "q": city, "units": own_units}

    async with AsyncHTTPClient() as client:
        response = await client.get(settings.base_url, params=params)

    data = response.json()
    code = str(data.get("cod", response.status_code))

    # Error handling
    if code != "200":
        message = data.get("message", "OpenWeatherMap request failed")
        logging.error("OpenWeatherMap error (%s): %s", code, message)
        status = 401 if code == "401" else 404
        raise HTTPException(status_code=status, detail=message)

    try:
        days_list = _group_by_day(data.get("list", []))
        if days - 1 >= len(days_list):
            raise IndexError("Day index out of range.")
        selected_day_items = days_list[days - 1]
    except (KeyError, IndexError) as e:
        logging.error(f"Data parsing error: {str(e)}")
        raise HTTPException(status_code=404, detail=f"Forecast data for {days} days is not available.")

    return parameter_handlers[endpoint](selected_day_items, city, days, unit)