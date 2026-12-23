import time
from unittest.mock import patch

import pytest

import tefnut.control.control as tef_control
from tefnut.utils.setting import settings


@pytest.fixture
def state():
    return {
        "temp time": time.time() - tef_control.DELAY_TEMP,
        "humidity time": time.time() - tef_control.OFF_DELAY_HUMIDITY,
        "temp delay": 0,
        "humidity delay": 0,
        "current_temp": None,
        "future_temp": None,
        "target_temp": None,
        "humidity": None,
        "target_humidity": 40,
        "auto_delta": 0,
        "mode": tef_control.MODE.AUTO,
        "state": tef_control.STATE.OFF,
    }


@pytest.fixture
def state_with_data():
    return {
        "temp time": time.time() - tef_control.DELAY_TEMP,
        "humidity time": time.time() - tef_control.OFF_DELAY_HUMIDITY,
        "temp delay": 0,
        "humidity delay": 0,
        "current_temp": -20,
        "future_temp": -20,
        "target_temp": -20,
        "humidity": 40,
        "auto_delta": 0,
        "target_humidity": 30,
        "mode": tef_control.MODE.AUTO,
        "state": tef_control.STATE.OFF,
    }


@pytest.fixture
def current_values():
    return {
        "current_temp": 5,
        "future_temp": 6,
        "target_temp": 5.5,
        "finish time": time.time(),
        "start time": time.time() - 1,
        "temp time": time.time() - 0.5,
        "humidity time": time.time() - 0.5,
        "humidity freshness": time.time() - 0.5,
        "temp delay": 7,
        "humidity delay": 7,
        "humidity": 45,
        "outdoor_humidity": 60,
    }


@pytest.fixture
def control(requests_mock):
    settings.set("GENERAL.mode", "AUTO")
    settings.set("GENERAL.auto_delta", 0)
    settings.set("GENERAL.deadband", 2)
    settings.set("GENERAL.manual_target", 40)
    settings.set("GENERAL.window_profile", "standard")
    return tef_control.TefnutController()


def test_normal_beavior(control, current_values, state):
    control.state = state
    assert control.data_collection_logic(current_values) == 0


def test_none_temp_setting(control, current_values, state):
    control.state = state

    current_values["current_temp"] = None
    control.data_collection_logic(current_values)
    assert control.state["current_temp"] is None
    assert control.humidifier_controller() == -1

    current_values["future_temp"] = None
    control.data_collection_logic(current_values)
    assert control.state["future_temp"] is None
    assert control.humidifier_controller() == -1

    current_values["target_temp"] = None
    control.data_collection_logic(current_values)
    assert control.state["target_temp"] is None
    assert control.humidifier_controller() == -1

    del current_values["current_temp"]
    control.data_collection_logic(current_values)
    assert control.state["current_temp"] is None
    assert control.humidifier_controller() == -1

    del current_values["future_temp"]
    control.data_collection_logic(current_values)
    assert control.state["future_temp"] is None
    assert control.humidifier_controller() == -1

    del current_values["target_temp"]
    control.data_collection_logic(current_values)
    assert control.state["target_temp"] is None
    assert control.humidifier_controller() == -1

    current_values["current_temp"] = 10
    current_values["future_temp"] = 11
    current_values["target_temp"] = 12
    control.data_collection_logic(current_values)
    assert control.state["current_temp"] == 10
    assert control.state["future_temp"] == 11
    assert control.state["target_temp"] == 12

    current_values["current_temp"] = None
    current_values["future_temp"] = None
    current_values["target_temp"] = None
    control.data_collection_logic(current_values)
    assert control.state["current_temp"] == 10
    assert control.state["future_temp"] == 11
    assert control.state["target_temp"] == 12

    del current_values["current_temp"]
    del current_values["future_temp"]
    del current_values["target_temp"]
    control.data_collection_logic(current_values)
    assert control.state["current_temp"] == 10
    assert control.state["future_temp"] == 11
    assert control.state["target_temp"] == 12


def test_none_temp_time(control, current_values, state):
    control.state = state
    init_time = control.state["temp time"]

    current_values["temp time"] = None
    control.data_collection_logic(current_values)
    assert init_time == control.state["temp time"]

    del current_values["temp time"]
    control.data_collection_logic(current_values)
    assert init_time == control.state["temp time"]

    current_values["temp time"] = init_time + 1
    control.data_collection_logic(current_values)
    assert init_time + 1 == control.state["temp time"]

    current_values["temp time"] = None
    control.data_collection_logic(current_values)
    assert init_time + 1 == control.state["temp time"]

    del current_values["temp time"]
    control.data_collection_logic(current_values)
    assert init_time + 1 == control.state["temp time"]


def test_none_humidity_setting(control, current_values, state):
    control.state = state

    current_values["humidity"] = None
    control.data_collection_logic(current_values)
    assert control.state["humidity"] is None
    assert control.humidifier_controller() == -1

    del current_values["humidity"]
    control.data_collection_logic(current_values)
    assert control.state["humidity"] is None
    assert control.humidifier_controller() == -1

    current_values["humidity"] = 10
    control.data_collection_logic(current_values)
    assert control.state["humidity"] == 10

    current_values["humidity"] = None
    control.data_collection_logic(current_values)
    assert control.state["humidity"] == 10

    del current_values["humidity"]
    control.data_collection_logic(current_values)
    assert control.state["humidity"] == 10


def test_none_humidity_time(control, current_values, state):
    control.state = state
    init_time = control.state["humidity time"]

    current_values["humidity time"] = None
    control.data_collection_logic(current_values)
    assert init_time == control.state["humidity time"]

    del current_values["humidity time"]
    control.data_collection_logic(current_values)
    assert init_time == control.state["humidity time"]

    current_values["humidity time"] = init_time + 1
    current_values["humidity freshness"] = init_time + 1
    control.data_collection_logic(current_values)
    assert init_time + 1 == control.state["humidity time"]

    current_values["humidity time"] = None
    current_values["humidity freshness"] = None
    control.data_collection_logic(current_values)
    assert init_time + 1 == control.state["humidity time"]

    del current_values["humidity time"]
    del current_values["humidity freshness"]
    control.data_collection_logic(current_values)
    assert init_time + 1 == control.state["humidity time"]

    current_values["humidity time"] = init_time + 100
    current_values["humidity freshness"] = init_time - 100
    control.data_collection_logic(current_values)
    assert init_time - 100 == control.state["humidity time"]


@pytest.mark.parametrize(
    ("temperature", "expected"),
    [
        (-50, 9),
        (-40, 9),
        (-35, 12),
        (-30, 15),
        (-25, 19),
        (-20.5, 22.6),
        (-20, 23),
        (-19.5, 23.6),
        (-15, 29),
        (-10, 35),
        (-9.75, 35.25),
        (-5, 40),
        (0, 40),
        (5, 40),
        (5.5, 40.5),
        (10, 45),
        (20, 45),
    ],
)
def test_standard_curve(control, temperature, expected):
    assert control.compute_automated_target(temperature) == expected


@pytest.mark.parametrize(("delta", "expected"), [(-2, 20.6), (2, 24.6), (None, 22.6)])
def test_auto_delta(control, delta, expected):
    settings.set("GENERAL.auto_delta", delta)
    assert control.compute_automated_target(-20.5) == expected


def test_negative_delta_cannot_produce_negative_rh(control):
    settings.set("GENERAL.auto_delta", -20)
    assert control.compute_automated_target(-40) == 0


@pytest.mark.parametrize(
    ("profile", "expected"),
    [
        ("energy_efficient", [15, 25, 35, 40, 40, 45]),
        ("unknown", [9, 15, 23, 35, 40, 45]),
        (None, [9, 15, 23, 35, 40, 45]),
    ],
)
def test_window_profile(control, profile, expected):
    settings.set("GENERAL.window_profile", profile)
    controller = tef_control.TefnutController()
    temperatures = [-40, -30, -20, -10, 0, 10]
    assert [controller.compute_automated_target(t) for t in temperatures] == expected


@pytest.mark.parametrize(
    ("temperature", "limit"), [(-40, 12), (-30, 18), (-20, 26), (-10, 38)]
)
def test_standard_profile_stops_at_nrcan_limit(
    control, state_with_data, temperature, limit
):
    control.state = state_with_data
    control.state["target_temp"] = temperature
    control.state["humidity"] = limit
    control.state["state"] = tef_control.STATE.ON
    control.humidifier.turn_on()
    assert control.humidifier_controller() == 2
    assert control.humidifier.get_value() == tef_control.STATE.OFF


def test_fractional_target_and_configured_deadband(control, state_with_data):
    settings.set("GENERAL.deadband", 1.5)
    control.state = state_with_data
    control.state["target_temp"] = 5.5
    control.state["target_humidity"] = 55
    for humidity, action in [(39, 0), (38, 1), (42, 0), (43, 2)]:
        control.state["humidity"] = humidity
        assert control.humidifier_controller() == action
        assert control.state["target_humidity"] == 40.5


def test_manual_high_humid_stopping(control, state_with_data):
    settings.set("GENERAL.mode", "MANUAL")
    state_with_data["mode"] = tef_control.MODE.MANUAL
    state_with_data["state"] = tef_control.STATE.ON
    control.humidifier.turn_on()
    control.state = state_with_data
    control.state["humidity delay"] = 0
    settings.set("GENERAL.manual_target", 20, persist=False)
    assert control.humidifier_controller() == 2
    assert control.state["state"] == tef_control.STATE.OFF


def test_manual_high_keep_humid_off(control, state_with_data):
    settings.set("GENERAL.mode", "MANUAL")
    state_with_data["mode"] = tef_control.MODE.MANUAL
    state_with_data["state"] = tef_control.STATE.OFF
    control.state = state_with_data
    assert control.humidifier_controller() == 0
    assert control.state["state"] == tef_control.STATE.OFF


def test_manual_low_keep_humid_on(control, state_with_data):
    settings.set("GENERAL.mode", "MANUAL")
    state_with_data["mode"] = tef_control.MODE.MANUAL
    state_with_data["state"] = tef_control.STATE.ON
    state_with_data["humidity"] = 20
    control.state = state_with_data
    control.humidifier.turn_on()
    assert control.humidifier_controller() == 0
    assert control.state["state"] == tef_control.STATE.ON


def test_manual_too_humid_starting(control, state_with_data):
    settings.set("GENERAL.mode", "MANUAL")
    state_with_data["mode"] = tef_control.MODE.MANUAL
    state_with_data["state"] = tef_control.STATE.OFF
    state_with_data["humidity"] = 20
    settings.set("GENERAL.manual_target", 30, persist=False)
    control.humidifier.turn_off()
    control.state = state_with_data
    assert control.humidifier_controller() == 1
    assert control.state["state"] == tef_control.STATE.ON


def test_start_delay(control, state_with_data):
    settings.set("GENERAL.mode", "MANUAL", persist=False)
    settings.set("GENERAL.manual_target", 30, persist=False)

    state_with_data["state"] = tef_control.STATE.OFF
    control.humidifier.turn_off()

    state_with_data["humidity"] = 31
    control.state = state_with_data
    assert control.humidifier_controller() == 0
    assert control.state["state"] == tef_control.STATE.OFF

    state_with_data["humidity"] = 30
    control.state = state_with_data
    assert control.humidifier_controller() == 0
    assert control.state["state"] == tef_control.STATE.OFF

    control.state["humidity"] = 29
    assert control.humidifier_controller() == 0
    assert control.state["state"] == tef_control.STATE.OFF

    control.state["humidity"] = 28
    assert control.humidifier_controller() == 0
    assert control.state["state"] == tef_control.STATE.OFF

    control.state["humidity"] = 27
    assert control.humidifier_controller() == 1
    assert control.state["state"] == tef_control.STATE.ON

    control.state["humidity"] = 26
    assert control.humidifier_controller() == 0
    assert control.state["state"] == tef_control.STATE.ON


def test_stop_delay(control, state_with_data):
    settings.set("GENERAL.mode", "MANUAL", persist=False)
    settings.set("GENERAL.manual_target", 30, persist=False)

    state_with_data["state"] = tef_control.STATE.ON

    state_with_data["humidity"] = 29
    control.state = state_with_data
    control.humidifier.turn_on()
    assert control.humidifier_controller() == 0
    assert control.state["state"] == tef_control.STATE.ON

    control.state["humidity"] = 30
    assert control.humidifier_controller() == 0
    assert control.state["state"] == tef_control.STATE.ON

    control.state["humidity"] = 31
    assert control.humidifier_controller() == 0
    assert control.state["state"] == tef_control.STATE.ON

    control.state["humidity"] = 32
    assert control.humidifier_controller() == 0
    assert control.state["state"] == tef_control.STATE.ON

    control.state["humidity"] = 33
    assert control.humidifier_controller() == 2
    assert control.state["state"] == tef_control.STATE.OFF

    control.state["humidity"] = 34
    assert control.humidifier_controller() == 0
    assert control.state["state"] == tef_control.STATE.OFF


def test_auto_high_humid_stopping(control, state_with_data):
    settings.set("GENERAL.mode", "AUTO", persist=False)
    state_with_data["state"] = tef_control.STATE.ON
    state_with_data["humidity"] = 40
    state_with_data["target_temp"] = -15
    control.state = state_with_data
    assert control.humidifier_controller() == 2
    assert control.state["state"] == tef_control.STATE.OFF


def test_auto_high_keep_humid_off(control, state_with_data):
    settings.set("GENERAL.mode", "AUTO", persist=False)
    state_with_data["state"] = tef_control.STATE.OFF
    state_with_data["humidity"] = 40
    state_with_data["target_temp"] = -15
    control.state = state_with_data
    assert control.humidifier_controller() == 0
    assert control.state["state"] == tef_control.STATE.OFF


def test_auto_low_humid_starting(control, state_with_data):
    settings.set("GENERAL.mode", "AUTO", persist=False)
    state_with_data["state"] = tef_control.STATE.OFF
    state_with_data["humidity"] = 20
    state_with_data["target_temp"] = -15
    control.state = state_with_data
    assert control.humidifier_controller() == 1
    assert control.state["state"] == tef_control.STATE.ON


def test_humidifier_fails_to_start(control, state_with_data, caplog):
    control.state = state_with_data
    control.state["humidity"] = 10

    with patch.object(control.humidifier, "turn_on") as turn_on:
        assert control.humidifier_controller() == -6

    turn_on.assert_called_once_with()
    assert control.humidifier.get_value() == tef_control.STATE.OFF
    assert "Humidifier and Logic are not in sync" in caplog.messages


def test_auto_low_keep_humid_on(control, state_with_data):
    settings.set("GENERAL.mode", "AUTO", persist=False)
    state_with_data["state"] = tef_control.STATE.ON
    state_with_data["humidity"] = 20
    state_with_data["target_temp"] = -15
    control.state = state_with_data
    control.humidifier.turn_on()
    assert control.humidifier_controller() == 0
    assert control.state["state"] == tef_control.STATE.ON


def test_temp_delay_auto_start(control, state_with_data):
    settings.set("GENERAL.mode", "AUTO", persist=False)
    settings.set("GENERAL.emergency_target", 30, persist=False)
    state_with_data["state"] = tef_control.STATE.OFF
    state_with_data["humidity"] = 10
    state_with_data["target_temp"] = -15
    control.state = state_with_data
    assert control.humidifier_controller() == 1
    assert control.state["state"] == tef_control.STATE.ON

    control.state["temp delay"] = tef_control.TEMP_EMERGENCY_DELAY
    control.state["state"] = tef_control.STATE.OFF
    assert control.humidifier_controller() == -4
    assert control.state["state"] == tef_control.STATE.ON
    assert control.state["mode"] == tef_control.MODE.TEMP_EMERGENCY


def test_temp_delay_auto_stay_on(control, state_with_data):
    settings.set("GENERAL.mode", "AUTO", persist=False)
    settings.set("GENERAL.emergency_target", 30, persist=False)
    state_with_data["state"] = tef_control.STATE.OFF
    state_with_data["humidity"] = 10
    state_with_data["target_temp"] = -15
    control.state = state_with_data
    assert control.humidifier_controller() == 1
    assert control.state["state"] == tef_control.STATE.ON

    settings.set("GENERAL.mode", "AUTO", persist=False)
    control.state["temp delay"] = tef_control.TEMP_EMERGENCY_DELAY
    assert control.humidifier_controller() == -5
    assert control.state["state"] == tef_control.STATE.ON
    assert control.state["mode"] == tef_control.MODE.TEMP_EMERGENCY


def test_temp_delay_auto_mode_stay_on(control, state_with_data):
    settings.set("GENERAL.mode", "AUTO", persist=False)
    settings.set("GENERAL.emergency_target", 30, persist=False)
    state_with_data["state"] = tef_control.STATE.OFF
    state_with_data["humidity"] = 10
    state_with_data["target_temp"] = -15
    control.state = state_with_data
    assert control.humidifier_controller() == 1
    assert control.state["state"] == tef_control.STATE.ON

    settings.set("GENERAL.mode", "AUTO", persist=False)
    control.state["temp delay"] = tef_control.TEMP_EMERGENCY_DELAY
    assert control.humidifier_controller() == -5
    assert control.state["state"] == tef_control.STATE.ON
    assert control.state["mode"] == tef_control.MODE.TEMP_EMERGENCY

    assert control.humidifier_controller() == 0
    assert control.state["state"] == tef_control.STATE.ON
    assert control.state["mode"] == tef_control.MODE.TEMP_EMERGENCY


def test_temp_delay_auto_stop_humid(control, state_with_data):
    settings.set("GENERAL.mode", "AUTO", persist=False)
    settings.set("GENERAL.emergency_target", 30, persist=False)
    state_with_data["state"] = tef_control.STATE.OFF
    state_with_data["humidity"] = 10
    state_with_data["target_temp"] = -15
    control.state = state_with_data
    assert control.humidifier_controller() == 1
    assert control.state["state"] == tef_control.STATE.ON

    settings.set("GENERAL.mode", "AUTO", persist=False)
    control.state["temp delay"] = tef_control.TEMP_EMERGENCY_DELAY
    assert control.humidifier_controller() == -5
    assert control.state["state"] == tef_control.STATE.ON
    assert control.state["mode"] == tef_control.MODE.TEMP_EMERGENCY

    control.state["humidity"] = 50
    assert control.humidifier_controller() == 2
    assert control.state["state"] == tef_control.STATE.OFF
    assert control.state["mode"] == tef_control.MODE.TEMP_EMERGENCY


def test_temp_delay_auto_start_humid(control, state_with_data):
    settings.set("GENERAL.mode", "AUTO", persist=False)
    settings.set("GENERAL.emergency_target", 30, persist=False)
    state_with_data["state"] = tef_control.STATE.OFF
    state_with_data["humidity"] = 50
    state_with_data["target_temp"] = -15
    control.state = state_with_data
    assert control.humidifier_controller() == 0
    assert control.state["state"] == tef_control.STATE.OFF

    settings.set("GENERAL.mode", "AUTO", persist=False)
    control.state["temp delay"] = tef_control.TEMP_EMERGENCY_DELAY
    assert control.humidifier_controller() == -5
    assert control.state["state"] == tef_control.STATE.OFF
    assert control.state["mode"] == tef_control.MODE.TEMP_EMERGENCY

    control.state["humidity"] = 10
    assert control.humidifier_controller() == 1
    assert control.state["state"] == tef_control.STATE.ON
    assert control.state["mode"] == tef_control.MODE.TEMP_EMERGENCY


def test_temp_delay_auto_stop_humid_on_start(control, state_with_data):
    settings.set("GENERAL.mode", "AUTO", persist=False)
    settings.set("GENERAL.emergency_target", 30, persist=False)
    state_with_data["state"] = tef_control.STATE.OFF
    state_with_data["humidity"] = 10
    state_with_data["target_temp"] = -15
    control.state = state_with_data
    assert control.humidifier_controller() == 1
    assert control.state["state"] == tef_control.STATE.ON

    settings.set("GENERAL.mode", "AUTO", persist=False)
    control.state["humidity"] = 50
    control.state["temp delay"] = tef_control.TEMP_EMERGENCY_DELAY
    assert control.humidifier_controller() == -3
    assert control.state["state"] == tef_control.STATE.OFF
    assert control.state["mode"] == tef_control.MODE.TEMP_EMERGENCY


def test_temp_delay_auto_start_humid_on_start(control, state_with_data):
    settings.set("GENERAL.mode", "AUTO", persist=False)
    settings.set("GENERAL.emergency_target", 30, persist=False)
    state_with_data["state"] = tef_control.STATE.OFF
    state_with_data["humidity"] = 50
    state_with_data["target_temp"] = -15
    control.state = state_with_data
    assert control.humidifier_controller() == 0
    assert control.state["state"] == tef_control.STATE.OFF

    settings.set("GENERAL.mode", "AUTO", persist=False)
    control.state["humidity"] = 10
    control.state["temp delay"] = tef_control.TEMP_EMERGENCY_DELAY
    assert control.humidifier_controller() == -4
    assert control.state["state"] == tef_control.STATE.ON
    assert control.state["mode"] == tef_control.MODE.TEMP_EMERGENCY


def test_weather_delay_manual(control, state_with_data):
    settings.set("GENERAL.mode", "MANUAL", persist=False)
    state_with_data["state"] = tef_control.STATE.OFF
    state_with_data["humidity"] = 10
    state_with_data["target_temp"] = -15
    control.state = state_with_data
    assert control.humidifier_controller() == 1
    assert control.state["state"] == tef_control.STATE.ON

    control.state["temp delay"] = tef_control.TEMP_EMERGENCY_DELAY + 1000
    control.state["state"] = tef_control.STATE.OFF
    assert control.humidifier_controller() == 1
    assert control.state["state"] == tef_control.STATE.ON
    assert control.state["mode"] != tef_control.MODE.TEMP_EMERGENCY


def test_humidity_delay(control, state_with_data):
    settings.set("GENERAL.mode", "AUTO", persist=False)
    state_with_data["state"] = tef_control.STATE.ON
    state_with_data["humidity"] = 10
    state_with_data["target_temp"] = -15
    control.state = state_with_data
    control.humidifier.turn_on()
    assert control.humidifier_controller() == 0
    assert control.state["state"] == tef_control.STATE.ON

    control.state["humidity delay"] = tef_control.HUMIDITY_EMERGENCY_DELAY
    assert control.humidifier_controller() == -2
    assert control.state["state"] == tef_control.STATE.OFF
    assert control.state["mode"] == tef_control.MODE.NO_HUMIDITY


def test_humidity_and_temp_delay(control, state_with_data):
    settings.set("GENERAL.mode", "AUTO", persist=False)
    state_with_data["state"] = tef_control.STATE.ON
    state_with_data["humidity"] = 10
    state_with_data["target_temp"] = -15
    control.state = state_with_data
    control.humidifier.turn_on()
    assert control.humidifier_controller() == 0
    assert control.state["state"] == tef_control.STATE.ON

    control.state["humidity delay"] = tef_control.HUMIDITY_EMERGENCY_DELAY
    control.state["temp delay"] = tef_control.TEMP_EMERGENCY_DELAY + 1000
    assert control.humidifier_controller() == -2
    assert control.state["state"] == tef_control.STATE.OFF
    assert control.state["mode"] == tef_control.MODE.NO_HUMIDITY


def test_off_mode_from_on(control, state_with_data):
    settings.set("GENERAL.mode", "OFF", persist=False)
    state_with_data["state"] = tef_control.STATE.ON
    state_with_data["humidity"] = 10
    control.state = state_with_data
    control.humidifier.turn_on()
    assert control.humidifier_controller() == -7
    assert control.state["state"] == tef_control.STATE.OFF


def test_off_mode_from_off(control, state_with_data):
    settings.set("GENERAL.mode", "OFF", persist=False)
    state_with_data["state"] = tef_control.STATE.OFF
    state_with_data["humidity"] = 50
    control.state = state_with_data
    control.humidifier.turn_on()
    assert control.humidifier_controller() == -7
    assert control.state["state"] == tef_control.STATE.OFF


@pytest.mark.parametrize(
    ("temperature", "previous", "ceiling", "expected"),
    [(-35, 40, 30, 12), (-10, 17, 30, 17), (0, 40, 18, 18), (0, 40, None, 20)],
)
def test_weather_emergency_ceiling(
    control, state_with_data, temperature, previous, ceiling, expected
):
    settings.set("GENERAL.emergency_target", ceiling)
    control.state = state_with_data
    control.state["target_temp"] = temperature
    control.state["target_humidity"] = previous
    control.state["temp delay"] = tef_control.TEMP_EMERGENCY_DELAY

    assert control.humidifier_controller() == -5
    assert control.state["target_humidity"] == expected
    assert settings.get("GENERAL.mode") == "AUTO"
    settings.set("GENERAL.auto_delta", 5)
    assert control.humidifier_controller() == 0
    assert control.state["target_humidity"] == expected


def test_weather_outage_and_recovery(control, current_values):
    settings.set("GENERAL.emergency_target", 20)
    current_values.update(current_temp=-19, future_temp=-22, target_temp=-20.5)
    control.data_collection_logic(current_values)
    assert control.state["target_humidity"] == 22.6

    control.state["temp delay"] = tef_control.TEMP_EMERGENCY_DELAY - 1
    failed = dict(current_values, current_temp=None, future_temp=None, target_temp=None)
    control.data_collection_logic(failed)
    assert control.state["mode"] == tef_control.MODE.AUTO
    assert control.state["target_humidity"] == 22.6

    control.state["temp delay"] += 1
    control.data_collection_logic(failed)
    assert control.state["mode"] == tef_control.MODE.TEMP_EMERGENCY
    assert control.state["target_humidity"] == 20

    current_values.update(current_temp=0, future_temp=1, target_temp=0)
    control.data_collection_logic(current_values)
    assert control.state["mode"] == tef_control.MODE.AUTO
    assert control.state["target_humidity"] == 40


@pytest.mark.parametrize("invalid", [float("nan"), -1, 101, "10", False])
def test_invalid_humidity_cannot_refresh_stale_reading(
    control, current_values, invalid
):
    current_values["humidity"] = 10
    control.data_collection_logic(current_values)
    assert control.state["state"] == tef_control.STATE.ON

    control.state["humidity delay"] = tef_control.HUMIDITY_EMERGENCY_DELAY
    current_values["humidity"] = invalid
    control.data_collection_logic(current_values)
    assert control.state["humidity"] == 10
    assert control.state["mode"] == tef_control.MODE.NO_HUMIDITY
    assert control.humidifier.get_value() == tef_control.STATE.OFF


def test_stale_indoor_reading_shuts_off_immediately(control, current_values):
    current_values["humidity"] = 10
    control.data_collection_logic(current_values)
    assert control.state["state"] == tef_control.STATE.ON

    current_values["humidity freshness"] = (
        time.time() - tef_control.HUMIDITY_EMERGENCY_DELAY
    )
    control.data_collection_logic(current_values)
    assert control.state["mode"] == tef_control.MODE.NO_HUMIDITY
    assert control.state["state"] == tef_control.STATE.OFF

    current_values["humidity freshness"] = time.time()
    control.data_collection_logic(current_values)
    assert control.state["mode"] == tef_control.MODE.AUTO
    assert control.state["state"] == tef_control.STATE.ON


def test_is_active(control):
    assert control.is_active() == control.ecobee.is_active()


@patch("tefnut.control.control.TefnutController.data_collection_logic")
@patch("tefnut.control.control.get_temperature")
@patch("tefnut.control.ecobee.ecobee.get_humidity")
def test_working_loop(ecobee, get_temperature, data_collection_logic, control):
    ecobee.return_value = 35
    get_temperature.return_value = (5, 10, 15, 40)
    control.controler_loop()
    ecobee.assert_called_once()
    get_temperature.assert_called_once()
    data_collection_logic.assert_called_once()
    params = data_collection_logic.call_args[0][0]

    output = {
        "humidity": 35,
        "current_temp": 5,
        "future_temp": 10,
        "target_temp": 15,
        "outdoor_humidity": 40,
    }

    assert output.items() <= params.items()


@patch("tefnut.control.control.TefnutController.data_collection_logic")
@patch("tefnut.control.control.get_temperature")
@patch("tefnut.control.ecobee.ecobee.get_humidity")
def test_ecobee_timeout(ecobee, get_temperature, data_collection_logic, control):
    control.state["humidity time"] = time.time() + 60 * 60 * 60
    ecobee.return_value = 35
    get_temperature.return_value = (5, 10, 15, 40)
    control.controler_loop()
    assert not ecobee.called
    get_temperature.assert_called_once()
    data_collection_logic.assert_called_once()
    params = data_collection_logic.call_args[0][0]

    output = {
        "current_temp": 5,
        "future_temp": 10,
        "target_temp": 15,
        "outdoor_humidity": 40,
    }

    not_output = {"humidity": 35}

    assert output.items() <= params.items()
    assert not not_output.items() <= params.items()
    control.state["humidity time"] = time.time() - 60 * 60


@patch("tefnut.control.control.TefnutController.data_collection_logic")
@patch("tefnut.control.control.get_temperature")
@patch("tefnut.control.ecobee.ecobee.get_humidity")
def test_weather_timeout(ecobee, get_temperature, data_collection_logic, control):
    control.state["temp time"] = time.time() + 60 * 60 * 60
    ecobee.return_value = 35
    get_temperature.return_value = (5, 10, 15, 40)
    control.controler_loop()
    assert not get_temperature.called
    ecobee.assert_called_once()
    data_collection_logic.assert_called_once()
    params = data_collection_logic.call_args[0][0]

    output = {"humidity": 35}

    not_output = {
        "current_temp": 5,
        "future_temp": 10,
        "target_temp": 15,
        "outdoor_humidity": 40,
    }

    assert output.items() <= params.items()
    assert not not_output.items() <= params.items()
    control.state["temp time"] = time.time() - 60 * 60


@patch("tefnut.control.control.TefnutController.data_collection_logic")
@patch("tefnut.control.ecobee.ecobee.get_humidity")
def test_ecobee_Exception(ecobee, data_collection_logic, control, caplog):
    control.state["temp time"] = time.time() + 60 * 60 * 60
    ecobee.side_effect = Exception("test")

    control.controler_loop()

    assert "control main loop exception" in caplog.text
    assert not data_collection_logic.called


def test_goodbye(control, caplog):
    control.goodbye()
    assert "GOODBYE" in caplog.text


def test_from_manual_to_auto(control, state_with_data):
    settings.set("GENERAL.mode", "MANUAL", persist=False)
    state_with_data["state"] = tef_control.STATE.OFF
    state_with_data["humidity"] = 45
    state_with_data["target_temp"] = -10
    settings.set("GENERAL.manual_target", 60, persist=False)
    control.state = state_with_data

    assert control.humidifier_controller() == 1
    assert control.state["state"] == tef_control.STATE.ON
    assert control.state["target_humidity"] == 60

    settings.set("GENERAL.mode", "AUTO", persist=False)
    assert control.humidifier_controller() == 2
    assert control.state["target_humidity"] == 35
