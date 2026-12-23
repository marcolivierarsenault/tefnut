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

current_temp_url = (
    "https://api.openweathermap.org/data/2.5/weather?lat=%s&lon=%s&appid=%s&units=metric"
    % (lat, lon, api_key)
)
future_temp_url = (
    "https://api.openweathermap.org/data/2.5/forecast?lat=%s&lon=%s&appid=%s&units=metric"
    % (lat, lon, api_key)
)


def get_temperature():
    """Return current, forecast and control temperatures (°C), and outdoor RH."""
    # current temp

    current_temp = None
    outdoor_humid = None
    try:
        response = requests.get(current_temp_url, timeout=10)
        logger.debug(response)
    except Exception as e:
        logger.warning("Get Weather HTTP error", exc_info=e)
        return (None, None, None, None)

    if response.status_code != 200:
        logger.warning(
            "Error from the OpenWeather API, code code : %d", response.status_code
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
            logger.debug(
                "Current weather parsed: temp=%s°C humidity=%s%%",
                current_temp,
                outdoor_humid,
            )
        except Exception as e:
            logger.warning(" Weather parsing JSON error", exc_info=e)
            return (None, None, None, None)

    # future temp
    future_temp = None
    try:
        response = requests.get(future_temp_url, timeout=10)
        logger.debug(response)
    except Exception as e:
        logger.warning("Get Weather forecast HTTP error", exc_info=e)
        return (None, None, None, None)

    if response.status_code != 200:
        logger.warning(
            "Error from the OpenWeather forecast API, code code : %d",
            response.status_code,
        )
        return (None, None, None, None)
    else:
        try:
            response = json.loads(response.text)
            current_time = int(time.time())
            logger.debug(response)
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
            logger.warning(" Weather forecast parsing JSON error", exc_info=e)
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
