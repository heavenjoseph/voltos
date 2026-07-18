import serial

class ESP32Reader:

    def __init__(self):
        self.ser = serial.Serial("COM8",115200,timeout=0.1)

        self.power=False
        self.mode=0
        self.accelerator=0
        self.brake=False

    def update(self):

        try:

            if self.ser.in_waiting:

                line=self.ser.readline().decode().strip()

                data=line.split(",")

                if len(data)==4:

                    self.power=bool(int(data[0]))
                    self.mode=int(data[1])
                    self.accelerator=int(data[2])
                    self.brake=bool(int(data[3]))

        except:
            pass