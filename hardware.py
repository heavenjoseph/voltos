from dataclasses import dataclass


@dataclass
class HardwareStatus:
    vehicle_ready: bool = True
    motor_online: bool = True
    brake_ready: bool = True
    battery_health_percent: float = 96.0

    @property
    def vehicle_label(self) -> str:
        return "Vehicle Ready" if self.vehicle_ready else "Vehicle Standby"

    @property
    def motor_label(self) -> str:
        return "Motor Online" if self.motor_online else "Motor Offline"

    @property
    def brake_label(self) -> str:
        return "Brake Ready" if self.brake_ready else "Brake Check"


class VehicleHardware:
    def __init__(self) -> None:
        self.status = HardwareStatus()

    def read_status(self) -> HardwareStatus:
        return self.status

    def set_braking(self, active: bool) -> None:
        self.status.brake_ready = True
        self.status.vehicle_ready = True
        self.status.motor_online = True
