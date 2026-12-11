import io
import math
import os
import serial
import time

from config import *
from toolbox.platform import Platform
from toolbox.utils.power_supply import PowerSupplyRessource
import toolbox.grabber.ImperxPyExt as imperx
import logging
import numpy as np
import cv2
from PIL import Image

frame_counter = 0  # Global frame counter
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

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
    
    SENSOR_EMULATOR_OFFSET = 0x60
    SENSOR_EMULATOR_30FPS = 0x01
    SENSOR_EMULATOR_60FPS = 0x02

   # Configure cammera to run in 30Hz
    platform.tc_camera_control.control(False)
    platform.tc_camera_config.set_predefined_config(1)
    platform.tc_camera_control.control(True)
    time.sleep(1)
    # Ensure output directory exists before grabber initialization
    os.makedirs("images", exist_ok=True)


    # Frame grabbing start
    start_grabber(frame_grabber=frame_grabber,
                    width=1280,
                    height=1024,
                    bitdepth=14,
                    pattern_name="No", # No Pattern check
                    dump_mode_name="All", # Dump all frames
                    dump_filename="images\\stream_record.raw.", # WARNING: the directory must exist !
                    buffer_size_in_frame=32,
                    enable_viewer=False, # No viewer
                    config_filename="",
                    external_process=True, # Enable recovery of frames in python
                    ignore_last_line=False,
                    ignore_first_frames=0)
    
    # Creating opencv window
    cv2.namedWindow('image', cv2.WINDOW_NORMAL)
    time.sleep(0.2)
    cv2.resizeWindow('image', 1280, 1024)
    start_time = time.time()

    # Grab image and display it
    while True:
        # Get frames in python
        frame = frame_grabber.Lock()
        image = np.asarray(frame)
        frame_grabber.Unlock()

        img = np.array(image, dtype=np.uint8)

        # Calculate FPS
        current_time = time.time()
        if current_time - start_time == 0:
            continue
        
        fps = 1 / (current_time - start_time) if current_time - start_time !=0 else 60
        start_time = current_time

        # Display FPS on the image
        cv2.putText(img, f"FPS: {fps:.2f}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,), 2)

        # Show the image
        cv2.imshow('image', img)
        # Wait for a key press and check for 'q' to quit
        key = cv2.waitKey(1) & 0xFF
        # Press 's' to manually save an uncompressed raw snapshot from Python
        if key == ord('s'):
            snap_path = f"images/snapshot_{int(time.time())}.raw"
            image.tofile(snap_path)
            logger.info("Saved single raw frame snapshot to %s", snap_path)

        if key == ord('q'):
            break

    cv2.destroyAllWindows()

    
    stop_grabber(frame_grabber=frame_grabber)
    
    platform.psu.power_off()

    frame_grabber.DeleteComPort()


if __name__ == "__main__":
    run()