"""
Created on Mon Mar 24 11:16:22 2025

@author: JBI
"""


"""
###############################################
##Title             : camera_client_rest_LX.py
##Description       : Open a REST communication to get images
##Author            : John Bigeon   @ Lambda-X
##Date              : 2025-03-24
##Version           : Test with
##Usage             : Python 3.10.12
                        conda create --name pylambda python=3.10.8 numpy
                        conda activate pylambda
                        pip install opencv-python (4.7.0.72)
                        pip install PyQt6 (6.5.0)
                        pip install requests
                        pip install Flask
##Script_version    : 0.0.1 (not_released)
##Output            : Nothing
##Notes             : This script is a draft.
Personal notes      :
To check            : Use template cam
###############################################
"""

###############################################
### Prerequisites
###############################################
import numpy as np
import time
import requests
import matplotlib.pyplot as plt
import argparse
import cv2
import threading
import logging
import os
import datetime
import io
from PIL import Image
from app.camera_base_LX import CameraBaseLX

###############################################
### Logger function, ...
###############################################
def setup_logger():
    # Configure logging with dynamic log file path
    log_dir = "Log"
    os.makedirs(log_dir, exist_ok=True)

    # Configure the root logger
    logging.basicConfig(level=logging.INFO)

    # Create a file handler for writing to the log file
    log_file = os.path.join(log_dir, "logfile_camera_client_rest_LX_{0:%Y-%m-%d_%H%M%S}.log".format(datetime.datetime.now()))
    file_handler = logging.FileHandler(log_file, mode="w")
    file_handler.setLevel(logging.INFO)

    # Create a stream handler for printing to the terminal
    stream_handler = logging.StreamHandler()
    stream_handler.setLevel(logging.INFO)

    # Remove spaming of matplotlib with font manager and PIL
    logging.getLogger("matplotlib.font_manager").setLevel(logging.WARNING)
   #  logging.getLogger("PIL").setLevel(logging.WARNING)
   #  logging.getLogger('PIL.TiffTags').setLevel(logging.WARNING)
   #  logging.getLogger("PIL").setLevel(logging.WARNING)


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

logger = logging.getLogger(__name__)

###############################################
### Class
###############################################
class Video(CameraBaseLX):
    def __init__(self, server_url="http://127.0.0.1:5000"):
        self.server_url = server_url
        self.standby = True
        self.thread = None
        self.frame = None

    def start(self):
        msg = requests.post(f"{self.server_url}/command/start").json()
        logger.info(f'Camera Client: started: {msg}')
        return msg

    def stop(self):
        msg = requests.post(f"{self.server_url}/command/stop").json()
        logger.info(f'Camera Client: closed: {msg}')
        return msg

    def capture(self):
        response = requests.get(f"{self.server_url}/command/capture")
        logger.info(f'Camera client: capture: {response}')

        if response.status_code == 200:
            # Read the binary response and convert it into a NumPy array
            image_bytes = io.BytesIO(response.content) # Read image data as bytes
            img = Image.open(image_bytes) # Open the image using PIL
            msg = np.array(img)
        else:
            msg = response.json()
        return msg

    def get_stack(self, nb_images):
        response = requests.get(f"{self.server_url}/command/get_stack/{nb_images}")
        logger.info(f'Camera client: get stack response: {response}')
        
        if response.status_code == 200:
            try:
                # Handle multi-page TIFF image response
                image_bytes = io.BytesIO(response.content)
                imgs = []
                # Open the TIFF as a multi-page image
                with Image.open(image_bytes) as img:
                    # Iterate through all the pages of the TIFF image
                    for i in range(img.n_frames):
                        img.seek(i)  # Move to the ith frame
                        imgs.append(np.array(img))  # Convert the frame to a NumPy array
                msg = np.array(imgs)  # Stack the images in a NumPy array
            except Exception as e:
                logger.error(f"Error while processing multi-page TIFF: {e}")
                msg = {"error": "Failed to process multi-page TIFF"}
        else:
            msg = response.json()  # Return error message if response is not 200

        return msg
    
    def get_live(self, callback):
        """
        Continuously fetch images from the server in streaming mode.
        Calls the provided callback function with each new image.
        """
        logger.info("Camera client: Streaming started")

        while self.standby:
            response = requests.get(f"{self.server_url}/command/capture", stream=True)
            logger.info(f"Camera client: Streaming response status: {response.status_code}")

            if response.status_code == 200:
                try:
                    # Read the binary response and convert it into a NumPy array
                    image_bytes = io.BytesIO(response.content) # Read image data as bytes
                    img = Image.open(image_bytes) # Open the image using PIL
                    self.frame = np.array(img)

                    if callback:
                        callback(self.frame)

                except Exception as e:
                    logger.error(f"Camera client: Error processing image - {e}")

            else:
                logger.error("Camera client: Failed to fetch live image.")

            #time.sleep(0.1)  # Simulate camera frame rate (adjustable)

        logger.info("Camera client: Streaming stopped")


    def start_streaming(self, callback=None):
        """
        Start live streaming in a separate thread.
        The callback function is called with each frame.
        """
        if self.thread is None or not self.thread.is_alive():
            self.standby = True
            self.thread = threading.Thread(target=self.get_live, args=(callback,))
            self.thread.daemon = True
            self.thread.start()
            logger.info("Camera client: Streaming thread started")

    def stop_streaming(self):
        """
        Stop the streaming thread safely.
        """
        if self.thread and self.thread.is_alive():
            self.standby = False
            time.sleep(0.1)
            self.thread.join()
            logger.info("Camera client: Streaming thread stopped")
            
    def suspend_streaming(self):
       if self.thread and self.thread.is_alive():
             self.standby = False
             logger.info("Camera client: Streaming suspended")

    def get_expo(self):
        msg = requests.get(f"{self.server_url}/param/expo").json()
        logger.info(f'Camera client: Get expo: {msg}')
        return msg['exposure_time']

    def set_expo(self, exposure_time):
        msg = requests.post(f"{self.server_url}/param/expo", json={"exposure_time": exposure_time}).json()
        logger.info(f'Camera client: Set expo: {msg}')
        return msg

    def get_gain(self):
        msg = requests.get(f"{self.server_url}/param/gain").json()
        logger.info(f'Camera client: Get gain: {msg}')
        return msg['gain']

    def set_gain(self, gain):
        msg = requests.post(f"{self.server_url}/param/gain", json={"gain": gain}).json()
        logger.info(f'Camera client: Set gain: {msg}')
        return msg

    def get_fps(self):
        msg = requests.get(f"{self.server_url}/param/fps").json()
        logger.info(f'Camera client: Get FPS: {msg}')
        return msg['fps']

    def set_fps(self, fps):
        msg = requests.post(f"{self.server_url}/param/fps", json={"fps": fps}).json()
        logger.info(f'Camera client: Set FPS: {msg}')
        return msg

    def get_dyn(self):
        msg = requests.get(f"{self.server_url}/param/dyn").json()
        logger.info(f'Camera client: Get dyn: {msg}')
        return msg['dynamic_range']

    def set_dyn(self, dyn):
        msg = requests.post(f"{self.server_url}param/dyn", json={"dyn": dyn}).json()
        logger.info(f'Camera client: Set dyn: {msg}')
        return msg

    def get_temp(self):
        msg = requests.get(f"{self.server_url}/param/temp").json()
        logger.info(f'Camera client: Get temp: {msg}')
        return msg['temperature']

    def get_firm(self):
        msg = requests.get(f"{self.server_url}/param/firm").json()
        logger.info(f'Camera client: Get firm: {msg}')
        return msg['firmware_version']

    def get_shutter(self):
        msg = requests.get(f"{self.server_url}/param/shutter").json()
        logger.info(f'Camera client: Get shutter: {msg}')
        return msg['shutter']

    def set_shutter(self, shutter):
        msg = requests.post(f"{self.server_url}/param/shutter", json={"shutter": shutter}).json()
        logger.info(f'Camera client: Set shutter: {msg}')
        return msg

    def get_version(self):
        msg = requests.get(f"{self.server_url}/param/version").json()
        logger.info(f'Camera client: Get version: {msg}')
        print(msg)
        return msg['version']

    def clear_mem(self):
        msg = requests.delete(f"{self.server_url}/param/mem").json()
        logger.info(f'Camera client: Clear mem: {msg}')
        return msg

    def get_param(self):
        msg = requests.get(f"{self.server_url}/param/params").json()
        logger.info(f'Camera client: Get param: {msg}')
        return msg

###############################################
### Main
###############################################
def main(server_url, live_capture=False):
    setup_logger()
    video_flux = Video(server_url)

    video_flux.set_fps(30)  # Set FPS before camera is started
    print(video_flux.start())  # Start camera
    print(video_flux.get_param())  # Get camera parameters

    print(video_flux.set_expo(20))  # Set exposure time
    print(video_flux.get_expo())  # Get updated exposure time
    print(video_flux.get_shutter())
    print(video_flux.set_shutter('On'))

    ###############################################
    # Test grabbed image (single and multiple)
    if not live_capture:
      single_img = video_flux.capture()
      print(f"Single image shape: {single_img.shape}")
      if single_img is not None:
         plt.imshow(single_img)
         plt.show(block=False)
         plt.pause(5.0)
         plt.close("all")

      imgs = video_flux.get_stack(100)
      print(f"Stack number of images: {len(imgs)}")
      print(f"Stack image shape: {imgs[0].shape}")

      print(video_flux.stop())  # Stop camera (start-stop sequence is required to allow a new start)


    ###############################################
    # Test live image
    if live_capture:
      image_ready_event = threading.Event()
      # callback may be called from another thread
      #In this example we must display image from the main thread, so we use an event to synchronize
      video_flux.start_streaming(lambda img : image_ready_event.set())
      time.sleep(1.0)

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
               cv2.resizeWindow('image', 1280, 1024)
               time.sleep(0.02)

         key = cv2.waitKey(1) & 0xFF
         if key == ord('q'):
               video_flux.suspend_streaming()
               break

      print("Stopping live streaming...")
      print(video_flux.stop())  # Stop camera

###############################################
### MAIN
###############################################
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='')
    parser.add_argument("--server_url", type=str, default='http://localhost:5000', help="URL of the server")
    parser.add_argument("--live", help="Enable live streaming mode", action='store_true')

    ###############################################
    # Get it
    args        = parser.parse_args()
    server_url  = args.server_url
    live_capture = args.live

    main(server_url, live_capture)
