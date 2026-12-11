import serial
import time

from config import *
from toolbox.platform import Platform
from toolbox.utils.power_supply import PowerSupplyRessource
import toolbox.grabber.ImperxPyExt as imperx
import logging

CAPTURE_DURATION = 1  # Duration in seconds for which frames will be captured

frame_counter = 0  # Global frame counter
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)
#logger.setLevel(logging.DEBUG)

def start_grabber(frame_grabber, width, height, bitdepth, pattern_name, dump_mode_name, dump_filename, buffer_size_in_frame, enable_viewer, config_filename, external_process, ignore_last_line=False, ignore_first_frames=30):
    """Helper function to start the grabber."""
    try:
        success = frame_grabber.Start(width, height, bitdepth, pattern_name, dump_mode_name, dump_filename, buffer_size_in_frame, enable_viewer, config_filename, external_process,ignore_last_line,ignore_first_frames)
        if not success:
            logger.error("Failed to start the grabber")
            raise RuntimeError("Grabber initialization failed")
        return frame_grabber
    except Exception as e:
        logger.exception("An error occurred while initializing the grabber: %s", e)
        raise

def stop_grabber(frame_grabber):
    """Helper function to stop the grabber."""
    result = frame_grabber.Stop()
    logger.error("Grabber stopped: %s", result)
    return result

def run():

    # Initialize grabber
    frame_grabber = imperx.FrameGrabber()

    # COM port to TIR camera creation
    frame_grabber.CreateComPort(int(tmtc_com_port.replace("COM", "")))

    logger.info("Initialize platform, power up camera")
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

    logger.info("Configure camera for 60Hz acquisition")
    # Configure cammera to run in 60Hz
    platform.tc_camera_control.control(False)
    platform.tc_camera_config.set_predefined_config(0)
    platform.tc_camera_control.control(True)

    # Frame grabbing start
    logger.info(f"Start capture to disk for {CAPTURE_DURATION}s")
    start_grabber(frame_grabber=frame_grabber,
                    width=1280,
                    height=1024,
                    bitdepth=14,
                    pattern_name="No", # No Pattern check
                    dump_mode_name="All", # Dump all frames
                    dump_filename="images\\stream_record.raw.", # WARNING: the directory must exist !
                    buffer_size_in_frame=4,
                    enable_viewer=False, # No viewer
                    config_filename="",
                    external_process=False, # Enable recovery of frames in python
                    ignore_last_line=False,
                    ignore_first_frames=0)
    
    time.sleep(CAPTURE_DURATION)  # Capture frames for the specified duration
    
    status = stop_grabber(frame_grabber=frame_grabber)
    print(f"Capture status = {status}")
    
    platform.psu.power_off()

    frame_grabber.DeleteComPort()


if __name__ == "__main__":
    run()