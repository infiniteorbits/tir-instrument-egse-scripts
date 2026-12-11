import serial
import time

from config import *
from toolbox.platform import Platform
from toolbox.utils.power_supply import PowerSupplyRessource
import toolbox.grabber.ImperxPyExt as imperx
import logging

TRIGGER_CONFIG_INDEX = 2   # Predefined configuration for triggered (one-shot) acquisition
GRAB_TIMEOUT = 4           # Seconds to wait after the trigger for the frame to reach the grabber
TRIGGER_PARAMETERS_ADDR = 0x00000048  # Configuration register trigger_parameters
TRIGGER_SOURCE_TC = 4                 # TriggerSourceEnum.telecommand (UART TC)

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def start_grabber(frame_grabber, width, height, bitdepth, pattern_name, dump_mode_name, dump_filename, buffer_size_in_frame, enable_viewer, config_filename, external_process, ignore_last_line=False, ignore_first_frames=30):
    """Helper function to start the grabber."""
    try:
        success = frame_grabber.Start(width, height, bitdepth, pattern_name, dump_mode_name, dump_filename, buffer_size_in_frame, enable_viewer, config_filename, external_process, ignore_last_line, ignore_first_frames)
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
    logger.info("Grabber stopped: %s", result)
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
    tmtc_serial_port = serial.Serial(tmtc_com_port, 115200, timeout=3)

    # Platform creation
    platform = Platform(tmtc_serial_port, power_supply_resource)

    # Power on the platform
    platform.psu.power_on()

    # Waiting camera to be ready
    time.sleep(6)

    try:
        logger.info(f"Configure camera for triggered acquisition (predefined config {TRIGGER_CONFIG_INDEX})")
        # Stop acquisition, load the trigger configuration, then arm the camera.
        # With this configuration, enabling acquisition does not output frames:
        # the camera waits for a trigger acquisition TC.
        platform.tc_camera_control.control(False)
        platform.tc_camera_config.set_predefined_config(TRIGGER_CONFIG_INDEX)

        # Select the UART telecommand as trigger source: write 4 at address 0x48
        # (configuration register index 18 = trigger_parameters, 4-byte registers from 0x0)
        logger.info(f"Write trigger_parameters @0x{TRIGGER_PARAMETERS_ADDR:08X} = {TRIGGER_SOURCE_TC}")
        config_accessor = platform.reg_camera_configuration.accessor  # RegisterAccessor
        config_accessor.write(TRIGGER_PARAMETERS_ADDR // 4, TRIGGER_SOURCE_TC)
        readback = config_accessor.read(TRIGGER_PARAMETERS_ADDR // 4)
        logger.info(f"trigger_parameters readback = {readback}")
        if readback != TRIGGER_SOURCE_TC:
            raise RuntimeError(f"trigger_parameters write failed: read back {readback}, expected {TRIGGER_SOURCE_TC}")

        platform.tc_camera_control.control(True)

        # Start the grabber BEFORE triggering so the single frame is not missed
        logger.info("Start grabber, waiting for triggered frame")
        start_grabber(frame_grabber=frame_grabber,
                      width=1280,
                      height=1024,
                      bitdepth=14,
                      pattern_name="No",  # No Pattern check
                      dump_mode_name="All",  # Dump every received frame (only one expected)
                      dump_filename="images\\trigger_record.raw.",  # WARNING: the directory must exist !
                      buffer_size_in_frame=4,
                      enable_viewer=False,  # No viewer
                      config_filename="",
                      external_process=False,
                      ignore_last_line=False,
                      ignore_first_frames=0)  # Must be 0, otherwise the single frame is discarded

        # Fire the trigger: the camera captures and outputs one image
        logger.info("Send trigger acquisition")
        platform.tc_camera_control.trigger_acquisition()

        time.sleep(GRAB_TIMEOUT)  # Let the frame reach the grabber and be dumped to disk

        status = stop_grabber(frame_grabber=frame_grabber)
        print(f"Capture status = {status}")

        platform.tc_camera_control.control(False)
    finally:
        platform.psu.power_off()
        frame_grabber.DeleteComPort()


if __name__ == "__main__":
    run()
