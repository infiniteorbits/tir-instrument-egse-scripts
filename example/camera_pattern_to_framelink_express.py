import serial
import time

from config import *
from toolbox.platform import Platform
from toolbox.utils.user_inputs import show_info
import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

def run():
    show_info("Power on the camera with 12V and over-current protection set at 1A. Then click OK to continue.")
    
    show_info("Create the COM port matching config.py with ImperX FrameLink Express COM port emulator tool. Then click OK to continue.")

    # TMTC serial connection creation
    tmtc_serial_port = serial.Serial(tmtc_com_port, 115200, timeout=1)

    # Platform creation
    platform = Platform(tmtc_serial_port)

    # Configure cammera to run in 30Hz
    platform.tc_camera_control.control(False)
    platform.tc_camera_config.set_predefined_config(0) # Free running full-scale @ 30Hz
    platform.reg_camera_configuration.sensor_emulator.emulator_selection = platform.reg_camera_configuration.SensorEmulatorSelection.full_scale_30fps
    platform.tc_camera_control.control(True)
    time.sleep(1)

    show_info("Click OK to stop image acquisition and exit script")

    platform.tc_camera_control.control(False)

if __name__ == "__main__":
    run()