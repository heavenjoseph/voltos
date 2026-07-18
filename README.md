# VoltOS

VoltOS is a complete PySide6 Software Defined Vehicle dashboard project. It presents an EV digital cockpit interface inspired by modern premium car clusters, with a custom QPainter speedometer, animated telemetry cards, keyboard driving controls, EV acceleration sound, and a live simulated vehicle data model.

## Folder Structure

```text
VoltOS/
├── main.py
├── dashboard.py
├── simulator.py
├── hardware.py
├── config.py
├── requirements.txt
├── README.md
├── ui/
│   └── dashboard.ui
├── widgets/
│   ├── __init__.py
│   ├── speedometer.py
│   ├── battery_card.py
│   ├── status_bar.py
│   └── info_card.py
├── assets/
│   ├── icons/
│   ├── fonts/
│   ├── sounds/
│   │   └── ev_acceleration.wav
│   └── backgrounds/
└── utils/
    ├── animations.py
    └── helpers.py
```

## Installation

Python 3.10 or newer is recommended.

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
python main.py
```

## Controls

| Key | Action |
| --- | --- |
| Up Arrow | Accelerate |
| Down Arrow | Coast / brake |
| Space | Brake with regenerative braking |
| D | Drive |
| R | Reverse |
| P | Park |
| N | Neutral |
| E | Eco mode |
| C | Normal mode |
| S | Sport mode |
| Esc | Close the dashboard |

For speed control, press `D` first, then hold the `Up Arrow`. The EV sound plays while the vehicle is accelerating and stops when acceleration is released.

## Features

- 1600 x 900 premium dark EV dashboard.
- Qt Designer `.ui` layout loaded at runtime with `QUiLoader`.
- Reusable custom `SpeedometerWidget` drawn fully with `QPainter`.
- Smooth speed needle animation with `QPropertyAnimation`.
- Live telemetry simulation for speed, range, battery, current, voltage, motor temperature, gear, and drive mode.
- Cockpit-style side cards for battery, voltage, current, power, temperature, and drive mode.
- Bottom vehicle indicator strip with headlights, seat belt, park brake, and fault status.
- Generated EV acceleration sound stored in `assets/sounds/ev_acceleration.wav`.
- Modular object-oriented architecture suitable for explaining in a faculty demonstration.

## Future Improvements

- Connect simulator values to real CAN, MQTT, or serial vehicle data.
- Add navigation, media, climate, and ADAS panels.
- Add theme switching and a settings screen.
- Add packaged executable builds for Windows demo machines.
