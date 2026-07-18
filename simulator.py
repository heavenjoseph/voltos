from dataclasses import dataclass

from config import MAX_SPEED_KMH


@dataclass
class ControlState:
    accelerating: bool = False
    braking: bool = False
    gear: str = "P"
    drive_mode: str = "Normal"


@dataclass
class Telemetry:
    speed: float = 0.0
    battery_percent: float = 86.0
    range_km: float = 384.0
    current_amp: float = 0.0
    voltage: float = 404.0
    motor_temperature: float = 34.0
    power_consumption: float = 0.0
    gear: str = "P"
    drive_mode: str = "Normal"
    acceleration: float = 0.0
    regen_kw: float = 0.0


class VehicleSimulator:
    def __init__(self) -> None:
        self.controls = ControlState()
        self.telemetry = Telemetry()
        self._battery_capacity_kwh = 92.0

    def set_accelerating(self, active: bool) -> None:
        self.controls.accelerating = active

    def set_braking(self, active: bool) -> None:
        self.controls.braking = active

    def set_gear(self, gear: str) -> None:
        if gear in {"P", "R", "N", "D"}:
            self.controls.gear = gear

    def set_drive_mode(self, mode: str) -> None:
        if mode in {"Eco", "Normal", "Sport"}:
            self.controls.drive_mode = mode

    def update(self, dt: float) -> Telemetry:
        mode_factor = {"Eco": 0.78, "Normal": 1.0, "Sport": 1.32}
        accel_force = 0.0

        if self.controls.gear in {"D", "R"} and self.controls.accelerating:
            accel_force = 28.0 * mode_factor[self.controls.drive_mode]

        drag = 1.2 + (self.telemetry.speed * 0.018)
        brake_force = 54.0 if self.controls.braking else 0.0

        if self.controls.gear in {"P", "N"}:
            accel_force = 0.0
            drag += 8.0 if self.telemetry.speed > 1.0 else 0.0

        acceleration = accel_force - drag - brake_force
        next_speed = self.telemetry.speed + acceleration * dt
        next_speed = max(0.0, min(float(MAX_SPEED_KMH), next_speed))

        regen_kw = 0.0
        if self.controls.braking and self.telemetry.speed > 4.0:
            regen_kw = min(78.0, self.telemetry.speed * 0.42)

        traction_kw = 0.0
        if accel_force > 0:
            traction_kw = min(360.0, (next_speed * 1.65 + accel_force * 5.5))

        idle_kw = 1.2
        net_kw = max(0.0, traction_kw + idle_kw - regen_kw * 0.62)
        drain_percent = (net_kw * dt / 3600.0) / self._battery_capacity_kwh * 100.0
        self.telemetry.battery_percent = max(
            4.0,
            min(100.0, self.telemetry.battery_percent - drain_percent),
        )

        target_temp = 32.0 + traction_kw * 0.09 + next_speed * 0.04
        self.telemetry.motor_temperature += (target_temp - self.telemetry.motor_temperature) * min(1.0, dt * 0.35)

        consumption = 11.5 + next_speed * 0.035 + traction_kw * 0.018
        if self.controls.drive_mode == "Sport":
            consumption *= 1.18
        if self.controls.drive_mode == "Eco":
            consumption *= 0.88

        voltage = 382.0 + self.telemetry.battery_percent * 0.32
        current = (traction_kw * 1000.0 / max(voltage, 1.0)) if traction_kw else 0.0

        usable_range = self.telemetry.battery_percent / 100.0 * 465.0
        range_penalty = 1.0 + max(0.0, next_speed - 95.0) * 0.002

        self.telemetry.speed = next_speed
        self.telemetry.current_amp = current
        self.telemetry.voltage = voltage
        self.telemetry.power_consumption = consumption
        self.telemetry.range_km = usable_range / range_penalty
        self.telemetry.gear = self.controls.gear
        self.telemetry.drive_mode = self.controls.drive_mode
        self.telemetry.acceleration = acceleration
        self.telemetry.regen_kw = regen_kw
        return self.telemetry
