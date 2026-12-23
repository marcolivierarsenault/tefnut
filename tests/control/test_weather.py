import logging
import time

import pytest
import requests

from tefnut.control.weather import calculate_target, get_temperature
from tefnut.utils.setting import settings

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


def test_target_calculation():
    assert calculate_target(-10, -10) == -10
    assert calculate_target(-10, -5) == -10
    assert calculate_target(-10, -20) == -15
    assert calculate_target(-10, 0) == -10
    assert calculate_target(-10, -11) == -10.5


def test_valide_returns_from_url(requests_mock, caplog):
    requests_mock.get(current_temp_url, json={"main": {"temp": 10, "humidity": 60}})
    requests_mock.get(
        future_temp_url,
        json={
            "list": [{"dt": int(time.time()) + 60 * 60 * 2, "main": {"temp": 20}}],
            "city": {"name": "test forecast location"},
        },
    )
    with caplog.at_level(logging.DEBUG, logger="main"):
        assert get_temperature() == (10, 20, 10, 60)
    assert "test forecast location" not in caplog.text


def test_valide_returns_from_url_second_forecast(requests_mock):
    requests_mock.get(current_temp_url, json={"main": {"temp": 10, "humidity": 60}})
    requests_mock.get(
        future_temp_url,
        json={
            "list": [
                {"dt": 1669075200 + 60 * 10, "main": {"temp": 20}},
                {"dt": 1669086000 + 60 * 60 * 4, "main": {"temp": 40}},
            ]
        },
    )
    assert get_temperature() == (10, 40, 10, 60)


def test_url_one_wrong_API(requests_mock):
    requests_mock.get(current_temp_url, status_code=401)
    assert get_temperature() == (None, None, None, None)


def test_url_two_wrong_API(requests_mock):
    requests_mock.get(current_temp_url, json={"main": {"temp": 10, "humidity": 60}})
    requests_mock.get(future_temp_url, status_code=401)
    assert get_temperature() == (None, None, None, None)


def test_unexpected_answer(requests_mock):
    requests_mock.get(current_temp_url, json={"main": {"temp": 10, "humidity": 60}})
    requests_mock.get(future_temp_url, json={"notList": [{"main": {"temp": 20}}]})
    assert get_temperature() == (None, None, None, None)


def test_none_json_answer(requests_mock):
    requests_mock.get(current_temp_url, text="test")
    requests_mock.get(future_temp_url, text="test")
    assert get_temperature() == (None, None, None, None)


def test_timeout_current(requests_mock):
    requests_mock.get(current_temp_url, exc=requests.exceptions.ConnectTimeout)
    assert get_temperature() == (None, None, None, None)


def test_timeout_future(requests_mock):
    requests_mock.get(current_temp_url, json={"main": {"temp": 10, "humidity": 60}})
    requests_mock.get(future_temp_url, exc=requests.exceptions.ConnectTimeout)
    assert get_temperature() == (None, None, None, None)


@pytest.mark.parametrize(
    ("endpoint", "description"), [("weather", "current"), ("forecast", "forecast")]
)
def test_http_failure_does_not_log_api_key(
    requests_mock, monkeypatch, caplog, endpoint, description
):
    dummy_key = "dummy-weather-api-key"
    monkeypatch.setattr("tefnut.control.weather.api_key", dummy_key)

    def fail_request(request, _context):
        raise requests.exceptions.ConnectionError(f"Connection failed: {request.url}")

    weather_url = "https://api.openweathermap.org/data/2.5/"
    if endpoint == "forecast":
        requests_mock.get(
            f"{weather_url}weather", json={"main": {"temp": 10, "humidity": 60}}
        )
    requests_mock.get(f"{weather_url}{endpoint}", text=fail_request)

    with caplog.at_level(logging.WARNING):
        assert get_temperature() == (None, None, None, None)

    assert requests_mock.last_request.qs["appid"] == [dummy_key]
    assert dummy_key not in caplog.text
    assert f"OpenWeather {description} request failed (ConnectionError)" in caplog.text


@pytest.mark.parametrize(
    ("current", "forecast", "humidity"),
    [
        (None, 10, 60),
        (10, 10, 101),
        (True, 10, 60),
        (10, None, 60),
        (10, float("nan"), 60),
        (10, 5, None),
    ],
)
def test_invalid_weather_is_unavailable(requests_mock, current, forecast, humidity):
    requests_mock.get(
        current_temp_url, json={"main": {"temp": current, "humidity": humidity}}
    )
    requests_mock.get(
        future_temp_url,
        json={"list": [{"dt": time.time() + 7200, "main": {"temp": forecast}}]},
    )
    assert get_temperature() == (None, None, None, None)
