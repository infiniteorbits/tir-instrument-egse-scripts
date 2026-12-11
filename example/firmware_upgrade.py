import serial
import time

from config import *
from toolbox.platform import Platform
import toolbox.firmware_upgrade as fw_upgr
from toolbox.utils.power_supply import PowerSupplyRessource
import toolbox.grabber.ImperxPyExt as imperx
import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

def run():

    # Initialize grabber
    frame_grabber = imperx.FrameGrabber()

    # COM port to TIR camera creation
    frame_grabber.CreateComPort(int(tmtc_com_port.replace("COM", "")))

    # VISA power supply creation
    power_supply_resource = PowerSupplyRessource().get_resource(power_supply_port)

    # TMTC serial connection creation
    tmtc_serial_port = serial.Serial(tmtc_com_port, 115200, timeout=1)

    # Platform creation
    platform = Platform(tmtc_serial_port, power_supply_resource)

    # Power on the platform
    platform.psu.power_on()

    # Waiting camera to be ready
    time.sleep(6)

    print(f"FPGA version ID = {hex(platform.reg_camera_status.fpga_version.value)}")
    print(f"SW revision ID = {hex(platform.reg_camera_status.sw_version.value)}")


    fw_byte_stream = bytes()
    with open('C:\\Users\\jl\\Documents\\resources\\obit\\obit_25110498.bin', 'rb') as file:
        fw_byte_stream = file.read()
        fw_upgr.firmware_upgrade(fw_byte_stream, platform.tc_firmware_upgrade)

    print("Firmware upgrade done. Camera will be power cycled to check revision")

    # Power off the plaform and wait a bit
    platform.psu.power_off()
    time.sleep(1)

    # Power on the platform again
    platform.psu.power_on()
    time.sleep(6)

    print(f"FPGA version ID = {hex(platform.reg_camera_status.fpga_version.value)}")
    print(f"SW revision ID = {hex(platform.reg_camera_status.sw_version.value)}")

    # Power off the plaform
    platform.psu.power_off()

    frame_grabber.DeleteComPort()


if __name__ == "__main__":
    run()