import time
import logging
from typing import Callable
from serial import Serial
import lab.visa.power_supplies.hmp as psu

from toolbox.framer import Framer, uint8_t, uint16_t, uint32_t, uint64_t, bytes_to_uint8_t
from toolbox.tmtc import TmtcFirmwareUpgrade, TmtcUserNvMem, TmtcCameraConfig, TmtcCameraControl

from toolbox.regmap.public_regmap import camera as camera
import toolbox.regmap.public_regmap as public_reg

logger = logging.getLogger(__name__)

NOMINAL_PLATFORM_VOLTAGE = 12
NOMINAL_PLATFORM_CURRENT_LIMIT = 1.0

VOLTAGE_LIMIT_LOW = 5.5
VOLTAGE_LIMIT_HIGH = 28


class RegisterAccessor():
    def __init__(self, read_function : Callable, write_function: Callable, offset: int, data_size: int) -> None:
        self.read_function: Callable = read_function
        self.write_function: Callable = write_function
        self.__offset = offset
        self.__data_size = data_size
        self.__conv_fct: Callable = self.__detect_conv_function()

    def read(self, index):
        if self.read_function is None:
            raise ValueError("Read function not provided.")
        
        read_target = self.__offset + index * self.__data_size
        read_addr, content = self.read_function(read_target, self.__data_size)
        if read_addr != read_target:
            raise Exception(
                f'Register index {index} read failed, returned address was {read_addr} instead of {read_target}.')

        return self.__conv_fct(content)

    def write(self, index, value: bytes | int) -> int:
        if self.write_function is None:
            raise ValueError("Write function not provided.")
        write_value: bytes
        if type(value) is int:
            write_value = value.to_bytes(self.__data_size, 'little')
        else:
            write_value = value

        write_target = self.__offset + index * self.__data_size
        write_addr = self.write_function(write_target, write_value)
        if write_addr != write_target:
            raise Exception(
                f'Register index {index} write failed, returned address was {write_addr} instead of {write_target}.')

    def __detect_conv_function(self) -> Callable:
        if self.__data_size == 1:
            return bytes_to_uint8_t
        if self.__data_size == 2:
            return uint16_t
        elif self.__data_size == 4:
            return uint32_t
        elif self.__data_size == 8:
            return uint64_t
        else:
            raise Exception(
                f'Unsupported data size {self.__data_size} for register {self.__offset}.')


class ReadOnlyRegisterAccessor(RegisterAccessor):
    def __init__(self, read_function : Callable, offset: int, data_size: int):
        super().__init__(read_function,None, offset, data_size)

    def write(self, index, value) -> int:
        raise NotImplementedError(
            "Write operation is not supported in ReadOnlyRegisterAccessor")


class WriteOnlyRegisterAccessor(RegisterAccessor):
    def __init__(self, write_function: Callable, offset: int, data_size: int):
        super().__init__(None,write_function, offset, data_size)

    def read(self, index) -> int:
        return 0


class Platform():
    def __init__(self, tmtc_uart: Serial, psu: psu.HmpSeries = None) -> None:
        """Platform emulation module.

        Args:
            tmtc_uart (Serial): Serial device to send TmTc to the Camera.

        Members:
            tmtc_uart (Serial): Serial device to send TmTc to the Camera.
            framer (Framer): Low level interface to frame buffer.
            tc_firmware_upgrade (TmtcFirmwareUpgrade): Firmware upgrade telecommands.
            tc_camera_config (TmtcCameraConfig): Camera configuration telecommands.
            tc_camera_control (TmtcCameraControl): Camera control telecommands.
            tc_user_nv_mem (TmtcUserNvMem): User non-volatile memory telecommands.
            reg_camera_configuration (Configuration): (R/W) Camera configuration registers.
            reg_camera_status (Status): (R) Camera status registers.
        """

        self.psu = PsuControl(psu)

        self.tmtc_uart = tmtc_uart
        self.framer = Framer(self.tmtc_uart)
        self.tc_firmware_upgrade = TmtcFirmwareUpgrade(self.framer)
        self.tc_camera_config = TmtcCameraConfig(self.framer)
        self.tc_camera_control = TmtcCameraControl(self.framer)
        self.tc_user_nv_mem = TmtcUserNvMem(self.framer)

        #Registers
        self.reg_camera_configuration = public_reg.Configuration(
            RegisterAccessor(self.tc_camera_config.read,self.tc_camera_config.write, camera.configuration.start_address, data_size=(camera.configuration.data_width // 8)))
        self.reg_camera_status = public_reg.Status(
            RegisterAccessor(self.tc_camera_config.read,self.tc_camera_config.write, camera.status.start_address, data_size=(camera.status.data_width // 8)))

class PsuControl():
    def __init__(self, hmp: psu.HmpSeries = None) -> None:

        #Power
        self.__hmp_channel = hmp.channels[0] if hmp is not None else None
        self.__current_limit = NOMINAL_PLATFORM_CURRENT_LIMIT
        self.__voltage = NOMINAL_PLATFORM_VOLTAGE
        self.__power_on_delay = 5
        self.__power_off_delay = 2
        self.__power_cycle_delay = 1
        self.is_powered = False

    def power_on(self):
        if self.__hmp_channel is None:
            logger.warning("No power supply connected.")
            return
        if self.is_powered:
            return

        assert VOLTAGE_LIMIT_LOW <= self.__voltage <= VOLTAGE_LIMIT_HIGH
        self.__hmp_channel.voltage = self.__voltage
        self.__hmp_channel.current = self.__current_limit
        self.__hmp_channel.enabled = True
        self.__hmp_channel.power_supply.output_enabled = True
        time.sleep(self.__power_on_delay)
        self.is_powered = True

    def power_off(self):
        if self.__hmp_channel is None:
            logger.warning("No power supply connected.")
        if not self.is_powered:
            return
        self.__hmp_channel.enabled = False
        self.__hmp_channel.power_supply.output_enabled = False
        time.sleep(self.__power_off_delay)
        self.is_powered = False

    def power_cycle(self):
        self.power_off()
        time.sleep(self.__power_cycle_delay)
        self.power_on()


    @property
    def current_limit(self):
        return self.__current_limit

    @current_limit.setter
    def current_limit(self, value):
        self.__current_limit = value

    @property
    def voltage(self):
        return self.__voltage

    @voltage.setter
    def voltage(self, value):
        self.__voltage = value

    @property
    def power_on_delay(self):
        return self.__power_on_delay

    @power_on_delay.setter
    def power_on_delay(self, value):
        self.__power_on_delay = value

    @property
    def power_off_delay(self):
        return self.__power_off_delay

    @power_off_delay.setter
    def power_off_delay(self, value):
        self.__power_off_delay = value

    @property
    def power_cycle_delay(self):
        return self.__power_cycle_delay

    @power_cycle_delay.setter
    def power_cycle_delay(self, value):
        self.__power_cycle_delay = value

    @property
    def hmp_channel(self):
        return self.__hmp_channel