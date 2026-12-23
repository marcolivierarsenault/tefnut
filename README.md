[![GitHub tag (latest by date)](https://img.shields.io/github/v/tag/marcolivierarsenault/tefnut?label=latest%20version)](https://github.com/marcolivierarsenault/tefnut/tags) [![tefnut testing](https://github.com/marcolivierarsenault/tefnut/actions/workflows/python-app.yml/badge.svg?branch=main)](https://github.com/marcolivierarsenault/tefnut/actions/workflows/python-app.yml) ![Python](https://img.shields.io/badge/python-3.15.3-blue) [![codecov](https://codecov.io/gh/marcolivierarsenault/tefnut/branch/main/graph/badge.svg?token=WCYXQXQVO3)](https://codecov.io/gh/marcolivierarsenault/tefnut) [![Maintenance](https://img.shields.io/badge/Maintained%3F-yes-green.svg)](https://github.com/marcolivierarsenault/tefnut/graphs/commit-activity)

# Tefnut

<img width="513" height="900" alt="image" src="https://github.com/user-attachments/assets/dffa7b63-ce5e-4317-b0bc-57fc9d10604f" />

`Tefnut (tfnwt) is a deity of moisture, moist air, dew and rain in Ancient Egyptian religion.` - [Wikipedia](https://en.wikipedia.org/wiki/Tefnut)

Tefnut controls a central humidifier using indoor relative humidity (RH) from Ecobee and outdoor temperatures from OpenWeatherMap. In cold weather it lowers the target to reduce the risk of condensation on windows.

## Automatic humidity control

In `AUTO`, Tefnut uses the colder of the current outdoor temperature and the average of the current and three-hour forecast temperatures. A drop from −19 °C to −22 °C gives a control temperature of −20.5 °C. A warming forecast leaves the current temperature in control.

Tefnut interpolates linearly between the values below, keeping fractional temperatures. For example, −20.5 °C gives a target of 22.6% RH on the standard profile. Beyond the ends of the table, the target stays at the nearest endpoint.

| Control temperature | Standard (default) | Energy efficient |
| ------------------- | ------------------ | ---------------- |
| −40 °C              | 9%                 | 15%              |
| −30 °C              | 15%                | 25%              |
| −25 °C              | 19%                | 30%              |
| −20 °C              | 23%                | 35%              |
| −15 °C              | 29%                | 40%              |
| −10 °C              | 35%                | 40%              |
| −5 °C               | 40%                | 40%              |
| 5 °C                | 40%                | 40%              |
| 10 °C               | 45%                | 45%              |

### Choosing settings

Edit the existing `[GENERAL]` section of `settings.toml` and restart Tefnut. The template uses these defaults.

```toml
[GENERAL]
mode = "AUTO"
window_profile = "standard"
auto_delta = 0
deadband = 2
emergency_target = 20
```

- Start with `standard` for conventional double glazing, mixed windows or uncertain insulation. Missing or unrecognized profiles use this curve. Choose `energy_efficient` only if the coldest windows can tolerate higher humidity.
- `auto_delta` shifts the whole curve in percentage points. For example, −2 changes a 35% target to 33%. The resulting target is bounded to 0–100% RH.
- `deadband` controls switching in both AUTO and MANUAL. At a 35% target with the default deadband, the relay starts below 33%, stops above 37% and holds its state at either boundary and in between.

### Why the targets drop in cold weather

[Natural Resources Canada, _Keeping the Heat In_, Table 9-1](https://natural-resources.canada.ca/sites/www.nrcan.gc.ca/files/energy/pdf/housing/Chapter9_e.pdf#page=6) gives condensation thresholds for two window types at 20 °C indoors. [AprilAire's humidifier manual, Table 1](https://www.aprilaire.com/docs/default-source/product-owners-manuals/humidifier/aprilaire-humidifier-model-600-owners-manual.pdf?sfvrsn=6#page=5) gives suggested settings in °F. Tefnut's curves are design choices informed by both references.

At −20 °C, NRCan lists 26% RH for standard windows. Tefnut targets 23% so that even with the default deadband, a whole-percent reading of 26% switches the humidifier off. A positive offset or wider deadband can use up this margin. Actual humidity can overshoot, and the humidifier cannot remove moisture.

Watch for persistent fog or frost during cold snaps and lower the offset if needed. Check the humidity range specified for your flooring, especially during prolonged extreme cold. Neither profile guarantees condensation-free windows or a minimum humidity for wood floors.

### Missing readings

Tefnut starts with the humidifier off and waits for indoor humidity and weather data. After startup, AUTO uses the last valid control temperature for up to three hours. At three hours, `TEMP_EMERGENCY` uses the lowest of the previous target, the curve value for that temperature including the offset, and `emergency_target`. Fresh weather restores AUTO immediately. MANUAL ignores weather outages.

**Upgrading** — An existing `emergency_target = 30` remains a 30% ceiling. Set it to 20 to adopt the new default. A last target of 15% stays at or below 15% with either setting.

If the indoor humidity reading is at least 20 minutes old, Tefnut switches off in both AUTO and MANUAL until a fresh reading arrives.

## Limitation

This implementation of Tefnut is only compatible with:

- Humidistat that can be control via simple dry switches
- Access to hardware to control Humidifier switch (e.g. Raspberry Pi)
- Ecobee smart thermostat to reed house ambiant humidity level.

Note: It is designed to be resonabily modular, so assuming you want to get humidity level from another source or you want to control Humidifier from something else than Rapberry pie, it should not be hard to replace in the source code.

## Configuration

- Installation and configuration [instruction available here](https://github.com/marcolivierarsenault/tefnut/wiki/Installation)
- Utilisation instruction can be [found here](https://github.com/marcolivierarsenault/tefnut/wiki/Usage)
