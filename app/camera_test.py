import argparse
import logging
import os
import time
import datetime
import threading
import numpy as np
import cv2
import matplotlib.pyplot as plt
import importlib

###############################################
### Logger function, ...
###############################################
def log_fun(prefix= "logfile_camera_test"):
    # Configure logging with dynamic log file path
    log_dir = "Log"
    os.makedirs(log_dir, exist_ok=True)

    # Configure the root logger
    logging.basicConfig(level=logging.DEBUG)

    # Remove spamming of findfont issue in debug
    logging.getLogger('matplotlib.font_manager').disabled = True
    logging.getLogger('PIL.ImagePlugin').disabled = True
    logging.getLogger('PIL.TiffTags').disabled = True
    logging.getLogger("PIL").disabled = True


    # Create a file handler for writing to the log file
    log_file = os.path.join(log_dir, prefix+"_{0:%Y-%m-%d_%H%M%S}.log".format(datetime.datetime.now()))
    file_handler = logging.FileHandler(log_file, mode="w")
    file_handler.setLevel(logging.INFO)

    # Create a stream handler for printing to the terminal
    stream_handler = logging.StreamHandler()
    stream_handler.setLevel(logging.INFO)

    # Define the log message format
    formatter = logging.Formatter("%(asctime)s; %(levelname)s; %(message)s")

    # Set the formatter for both handlers
    file_handler.setFormatter(formatter)
    stream_handler.setFormatter(formatter)

    # Get the root logger and clear any existing handlers
    root_logger = logging.getLogger()
    root_logger.handlers.clear()

    # Add the handlers to the root logger
    root_logger.addHandler(file_handler)
    root_logger.addHandler(stream_handler)



def main_v01(implementation: str, init_args):
    # Import the implementation
    module = importlib.import_module(implementation)

    # Init.
    time_start = time.time()
    # Create a new instance of the Video class
    if init_args is None or len(init_args) == 0:
        video_flux = module.Video()
    else:
        video_flux = module.Video(*init_args)
    logging.info(video_flux.version())
    video_flux.start()
    logging.info("version used is: %s", video_flux.version())
    logging.info("Firmware used is: %s", video_flux.get_firm()) 

    time.sleep(1.0)
    video_flux.set_expo(5000)
    logging.info('Exposure time is: %f' % video_flux.get_expo())

    time.sleep(1.0)
    video_flux.set_gain(1)
    logging.info("FPS is: %d" % video_flux.get_gain())

    video_flux.set_fps(1)
    logging.info("FPS is: %d" % video_flux.get_fps())

    logging.info("Dynamic range is: %d" % video_flux.get_dyn())

    logging.info("Temperature is: %f" % video_flux.get_temp())

    video_flux.set_shutter('On')
    logging.info("Shutter: %s" % video_flux.get_shutter())
    video_flux.set_shutter('Off')
    logging.info("Shutter: %s" % video_flux.get_shutter())

    video_flux.clear_mem()

    logging.info("Shutter:\n%s" % video_flux.get_param())

    # Grab one image
    single_img = video_flux.capture()
    if single_img is not None:
        plt.imshow(single_img)
        plt.show(block=False)
        plt.pause(2.0)
        plt.close("all")


    imgs = video_flux.get_stack(5)
    for img in imgs:
        plt.imshow(img)
        plt.show(block=False)
        plt.pause(0.5)
        plt.close("all")


    image_ready_event = threading.Event()
     # callback may be called from another thread
     #In this example we must display image from the main thread, so we use an event to synchronize
    video_flux.start_streaming(lambda img : image_ready_event.set()) 
    time.sleep(1.0)

    ###############################################
    # Test live image
    cv2.namedWindow('image', cv2.WINDOW_NORMAL)
    time.sleep(0.2)
    while True:
        if image_ready_event.is_set() and video_flux.frame is not None:
            # Subtract the background image in signed array
            if video_flux.frame is None:
                continue
            img = np.array(video_flux.frame, dtype=np.int32)
            # Convert to 8-bit unsigned integer
            img = cv2.normalize(img, None, 0, 255, cv2.NORM_MINMAX)
            img = np.uint8(img)
            image_ready_event.clear()

            cv2.imshow('image', img)
            cv2.resizeWindow('image', 500, 500)
            time.sleep(0.02)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break

    time.sleep(1)
    time.sleep(0.1)
    cv2.destroyAllWindows()
    time.sleep(1.0)
    video_flux.stop_streaming()

    # Com.
    logging.info("disconnected")

    # Clean up
    video_flux.stop()

    time_end = time.time()

    time_delay = (time_end - time_start) / 60
    logging.info("Timing=%2.3f minutes" % time_delay)

###############################################
### Main Test using: python -m lib_lx.base.camera_test --impl lib_lx.base.camera_on_disk 
###############################################
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='')
    parser.add_argument("--impl", type=str, default='lib_lx.base.camera_on_disk', help="fully qualified name of the implementation to test")
    parser.add_argument("impl_args", nargs=argparse.REMAINDER, help="implementation specific arguments")


    ###############################################
    # Get it
    args            = parser.parse_args()
    implementation  = args.impl
    impl_args       = args.impl_args
    log_fun()
    main_v01(implementation, impl_args)
