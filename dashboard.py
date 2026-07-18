from PySide6.QtCore import QEvent, QTimer, Qt
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import QApplication, QFrame, QGridLayout, QLabel, QMainWindow

from config import TIMER_INTERVAL_MS, UI_FILE, WINDOW_HEIGHT, WINDOW_WIDTH
from hardware import VehicleHardware
from simulator import VehicleSimulator
from utils.animations import make_animation
from utils.ev_sound import EvSoundEngine
from utils.helpers import format_date, format_time
from widgets import (
    BatteryCockpitCard,
    BottomIndicators,
    DriveModeCard,
    InfoCard,
    PowerGaugeCard,
    SpeedometerWidget,
    TemperatureCard,
)


class DashboardWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("VoltOS - EV Digital Cockpit")
        self.resize(WINDOW_WIDTH, WINDOW_HEIGHT)

        self.simulator = VehicleSimulator()
        self.hardware = VehicleHardware()
        self.sound_engine = EvSoundEngine()
        self.speedometer = SpeedometerWidget()
        self.speed_animation = make_animation(self.speedometer, b"speed", 120)
        self._last_speed = 0.0

        self._load_ui()
        self._build_cards()
        self._connect_timer()

    def _load_ui(self) -> None:
        loader = QUiLoader()
        ui = loader.load(str(UI_FILE), self)
        if ui is None:
            raise RuntimeError(f"Unable to load UI file: {UI_FILE}")

        self.setCentralWidget(ui)
        QApplication.instance().installEventFilter(self)

        self.speedometer_frame = ui.findChild(QFrame, "speedometerFrame")
        layout = QGridLayout(self.speedometer_frame)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.speedometer, 0, 0)

        self.left_panel = ui.findChild(QFrame, "leftCards")
        self.right_panel = ui.findChild(QFrame, "rightCards")
        self.status_frame = ui.findChild(QFrame, "statusFrame")
        self.header_mode = ui.findChild(QLabel, "headerModeLabel")
        self.header_gear = ui.findChild(QLabel, "headerGearLabel")
        self.time_label = ui.findChild(QLabel, "timeLabel")
        self.date_label = ui.findChild(QLabel, "dateLabel")

    def _build_cards(self) -> None:
        left_layout = QGridLayout(self.left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(18)

        right_layout = QGridLayout(self.right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(18)

        self.battery_card = BatteryCockpitCard()
        self.voltage_card = InfoCard("VOLTAGE", "V")
        self.current_card = InfoCard("Current", "A")
        self.current_card.title_label.setText("CURRENT")

        self.power_card = PowerGaugeCard()
        self.temperature_card = TemperatureCard()
        self.mode_card = DriveModeCard()

        for row, card in enumerate([self.battery_card, self.voltage_card, self.current_card]):
            left_layout.addWidget(card, row, 0)

        for row, card in enumerate([self.power_card, self.temperature_card, self.mode_card]):
            right_layout.addWidget(card, row, 0)

        status_layout = QGridLayout(self.status_frame)
        status_layout.setContentsMargins(0, 0, 0, 0)
        self.status_bar = BottomIndicators()
        status_layout.addWidget(self.status_bar, 0, 0)

    def _connect_timer(self) -> None:
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(TIMER_INTERVAL_MS)

    def _tick(self) -> None:
        dt = TIMER_INTERVAL_MS / 1000.0
        telemetry = self.simulator.update(dt)
        self.speed_animation.stop()
        self.speed_animation.setStartValue(self._last_speed)
        self.speed_animation.setEndValue(telemetry.speed)
        self.speed_animation.start()
        self._last_speed = telemetry.speed
        self.speedometer.set_drive_mode(telemetry.drive_mode)
        self.speedometer.add_odometer_distance(telemetry.speed * dt / 3600.0)
        sound_active = self.simulator.controls.accelerating and telemetry.gear in {"D", "R"}
        self.sound_engine.update(telemetry.speed, sound_active)

        self.battery_card.set_values(telemetry.battery_percent, telemetry.range_km)
        self.current_card.set_numeric_value(telemetry.current_amp, 0)
        self.power_card.set_power(max(telemetry.current_amp * telemetry.voltage / 1000.0, 0.0))
        self.voltage_card.set_numeric_value(telemetry.voltage, 0)
        self.temperature_card.set_temperature(telemetry.motor_temperature)
        self.mode_card.set_mode(telemetry.drive_mode)

        self.time_label.setText(format_time())
        self.date_label.setText(format_date())
        self.header_mode.setText(telemetry.drive_mode.upper())
        self.header_gear.setText(telemetry.gear)

    def eventFilter(self, watched, event) -> bool:
        if event.type() == QEvent.Type.KeyPress and not event.isAutoRepeat():
            self._handle_key_press(event.key())
        elif event.type() == QEvent.Type.KeyRelease and not event.isAutoRepeat():
            self._handle_key_release(event.key())
        return super().eventFilter(watched, event)

    def _handle_key_press(self, key: int) -> None:
        if key == Qt.Key.Key_Up:
            self.simulator.set_accelerating(True)
        elif key == Qt.Key.Key_Down or key == Qt.Key.Key_Space:
            self.simulator.set_braking(True)
            self.hardware.set_braking(True)
        elif key == Qt.Key.Key_D:
            self.simulator.set_gear("D")
        elif key == Qt.Key.Key_R:
            self.simulator.set_gear("R")
        elif key == Qt.Key.Key_P:
            self.simulator.set_gear("P")
        elif key == Qt.Key.Key_N:
            self.simulator.set_gear("N")
        elif key == Qt.Key.Key_E:
            self.simulator.set_drive_mode("Eco")
        elif key == Qt.Key.Key_S:
            self.simulator.set_drive_mode("Sport")
        elif key == Qt.Key.Key_C:
            self.simulator.set_drive_mode("Normal")
        elif key == Qt.Key.Key_Escape:
            self.close()

    def _handle_key_release(self, key: int) -> None:
        if key == Qt.Key.Key_Up:
            self.simulator.set_accelerating(False)
        elif key == Qt.Key.Key_Down or key == Qt.Key.Key_Space:
            self.simulator.set_braking(False)

    def closeEvent(self, event) -> None:
        self.sound_engine.stop()
        super().closeEvent(event)
