import json
import logging
import time
from math import isfinite

import requests

from tefnut.utils.setting import settings

logger = logging.getLogger("main")


api_key = settings.get("WEATHER.api_key")
lat = settings.get("WEATHER.lat")
lon = settings.get("WEATHER.lon")

current_temp_url = "https://api.openweathermap.org/data/2.5/weather"
future_temp_url = "https://api.openweathermap.org/data/2.5/forecast"


def get_temperature():
    """Return current, forecast and control temperatures (°C), and outdoor RH."""
    # current temp

    current_temp = None
    outdoor_humid = None
    params = {"lat": lat, "lon": lon, "appid": api_key, "units": "metric"}
    try:
        response = requests.get(current_temp_url, params=params, timeout=10)
    except Exception as e:
        # Request exceptions can include the full URL and its API key.
        logger.warning("OpenWeather current request failed (%s)", type(e).__name__)
        return (None, None, None, None)

    logger.debug("Current weather API response status: %d", response.status_code)
    if response.status_code != 200:
        logger.warning(
            "OpenWeather current request returned HTTP %d", response.status_code
        )
        return (None, None, None, None)
    else:
        try:
            current = json.loads(response.text)["main"]
            current_temp = current["temp"]
            outdoor_humid = current["humidity"]
            if (
                type(current_temp) not in (int, float)
                or not isfinite(current_temp)
                or type(outdoor_humid) not in (int, float)
                or not 0 <= outdoor_humid <= 100
            ):
                raise ValueError("Invalid current weather")
            logger.debug("Current weather parsed successfully")
        except Exception as e:
            logger.warning(
                "OpenWeather current response parsing failed (%s)", type(e).__name__
            )
            return (None, None, None, None)

    # future temp
    future_temp = None
    try:
        response = requests.get(future_temp_url, params=params, timeout=10)
    except Exception as e:
        logger.warning("OpenWeather forecast request failed (%s)", type(e).__name__)
        return (None, None, None, None)

    logger.debug("Forecast API response status: %d", response.status_code)
    if response.status_code != 200:
        logger.warning(
            "OpenWeather forecast request returned HTTP %d", response.status_code
        )
        return (None, None, None, None)
    else:
        try:
            response = json.loads(response.text)
            current_time = int(time.time())
            # For some reason the open weather API, seems to be changing prediction in the last 1.5 hours of the 3 h windows
            if (60 * 60 * 1.5) + current_time < response["list"][0]["dt"]:
                # Take first record, we are in the first 1.5 hour of the window
                future_temp = response["list"][0]["main"]["temp"]
                logger.debug("Taking first forecast")
            else:
                # Take second record, we are in the second 1.5 hour of the window
                future_temp = response["list"][1]["main"]["temp"]
                logger.debug("Taking second forecast")
            if type(future_temp) not in (int, float) or not isfinite(future_temp):
                raise ValueError("Invalid forecast temperature")
        except Exception as e:
            logger.warning(
                "OpenWeather forecast response parsing failed (%s)", type(e).__name__
            )
            return (None, None, None, None)

    return (
        current_temp,
        future_temp,
        calculate_target(current_temp, future_temp),
        outdoor_humid,
    )


def calculate_target(current_temp: float, future_temp: float) -> float:
    """Anticipate half of a forecast drop without anticipating warming."""
    return min(current_temp, (current_temp + future_temp) / 2)
