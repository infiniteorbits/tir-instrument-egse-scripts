"""
Created on Mon Mar 24 11:14:12 2025

@author: JBI
"""

"""
###############################################
##Title             : camera_server_rest_LX.py
##Description       : Open a REST communication to send images
##Author            : John Bigeon @ Lambda-X
##Date              : 20240324
##Version           : Test with
##Usage             : Python 3.10.12
                        conda create --name pylambda python=3.10.12 numpy
                        conda activate pylambda
                        pip install opencv-python (4.7.0.72)
                        pip install requests
                        pip install Flask
##Script_version    : 0.0.1 (not_release)
##Output            : Nothing
##Notes             : TODO:
###############################################
"""

###############################################
### Prerequisites
###############################################
from flask import Flask, jsonify, request, send_file
from toolbox.platform import Platform
from toolbox.utils.power_supply import PowerSupplyRessource
import toolbox.grabber.ImperxPyExt as imperx
from app.config import *

import logging
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

import time
import serial
import numpy as np
import cv2
import io
from PIL import Image
import os

###############################################
### Class
###############################################
app = Flask(__name__)

class CameraServer:
    def __init__(self):
        log_dir = "Log"
        os.makedirs(log_dir, exist_ok=True)
        logging.basicConfig(level=logging.INFO)
        self.connected = False
        self.exposure_time = 10  # Default exposure time in ms
        self.gain = 1  # Default gain
        self.fps = 30  # Default FPS
        self.dynamic_range = 14  # Default dynamic range in bits
        self.temperature = 25.0  # Simulated temperature
        self.firmware_version = "0.0.0"
        self.wrapper_version = "1.0.0"
        self.memory = []
        self.shutter_status = True
        self.grabber = None
        self.power_supply_resource = None
        self.platform = None
        self.power_supply = None
        self.tmtc_serial_port = None

    def start(self):
        """Connect to the camera"""
        self.connected = True

        try:
            self.grabber = imperx.FrameGrabber()
        except Exception as e:
            logger.exception("An error occurred while initializing the grabber: %s", e)
            raise        
        self.grabber.CreateComPort(int(tmtc_com_port.replace("COM", "")))

        self.power_supply_resource = PowerSupplyRessource()
        self.power_supply = self.power_supply_resource.get_resource(power_supply_port)
        self.tmtc_serial_port = serial.Serial(tmtc_com_port, 115200, timeout=1)
        self.platform = Platform(self.tmtc_serial_port, self.power_supply )

        self.platform.psu.power_on()

        # Waiting camera to be ready
        time.sleep(6)

        # Fetch camera information
        sw_version = self.platform.reg_camera_status.sw_version.value
        sw_version_str = str((sw_version & 0xFF000000) >> 24) + "." \
                       + str((sw_version & 0x00FF0000) >> 16) + "." \
                       + str((sw_version & 0x0000FFFF))
        fpga_version = self.platform.reg_camera_status.fpga_version.value
        self.firmware_version = str(f"SW v{sw_version_str} - FPGA v{hex(fpga_version)}")
        
        # Configure camera to run in 60Hz
        self.platform.tc_camera_control.control(False)
        if self.fps == 60:
            self.platform.tc_camera_config.set_predefined_config(1) 
        else:
            self.platform.tc_camera_config.set_predefined_config(0)

        # Start acquisition
        logger.info(">> tc_camera_control.control(True)")
        self.platform.tc_camera_control.control(True)
        logger.info(">> _start_grabber")
        self._start_grabber()
        time.sleep(2)

        return jsonify({"status": "Camera connected"})

    def stop(self):
        """Disconnect from the camera"""
        # Stop acquisition
        logger.info(">> _stop_grabber")
        self._stop_grabber()
        logger.info(">> tc_camera_control.control(False)")
        self.platform.tc_camera_control.control(False)

        self.connected = False
        if self.platform is not None and self.grabber is not None and self.tmtc_serial_port is not None:
            self.grabber.Stop()
            self.platform.psu.power_off()
            self.power_supply_resource.close_resource()
            self.tmtc_serial_port.close()
            self.tmtc_serial_port = None
            self.grabber.DeleteComPort()
            del self.grabber
            self.grabber = None
            self.platform = None

            
        return jsonify({"status": "Camera disconnected"})

    def _start_grabber(self):
        try:
            # Start the grabber with the specified parameters
            width=1280
            height=1024
            bitdepth=self.dynamic_range
            pattern_name="No" # No Pattern check
            dump_mode_name="No" # No Dump frame
            dump_filename=""
            buffer_size_in_frame=32
            enable_viewer=False, # No viewer
            config_filename=""
            external_process=True # Enable recovery of frames in python
            ignore_last_line=False
            ignore_first_frames=0

            success = self.grabber.Start(width, height, bitdepth, pattern_name, dump_mode_name, dump_filename, 
                                         buffer_size_in_frame, enable_viewer, config_filename, external_process, 
                                         ignore_last_line, ignore_first_frames)
            if not success:
                return jsonify({"status": f"Failed to start the grabber"})
        except Exception as e:
            return jsonify({"status": f"An error occurred while initializing the grabber: {e}"})

    def _stop_grabber(self):
        if self.grabber is not None:
            return self.grabber.Stop()
        return None

    def _get_grabbing_status(self):
        if self.grabber is not None:
            return self.grabber.GetStatusStats().get("status")
        return None
       
    def _configure_camera_params_from_fps(self, fps):
       if fps == 30:
           self.platform.tc_camera_config.set_predefined_config(0)
       elif fps == 60:
           self.platform.tc_camera_config.set_predefined_config(1)
       else:
           assert False, "FPS not supported"

    def capture(self):
        """Capture a single image"""
        logger.info("> capture")
        if not self.connected:
            return jsonify({"error": "Camera not connected"}), 400

        logger.info(">> grabber.Lock")
        frame = self.grabber.Lock()
        image = np.asarray(frame)
        self.grabber.Unlock()
        logger.info("<< grabber.Unlock")
        
        img = Image.fromarray(image)  # Ensure correct mode (grayscale)
        
        # Save to BytesIO as PNG
        image_bytes = io.BytesIO()
        img.save(image_bytes, format='TIFF')  
        image_bytes.seek(0)
        #return jsonify({"image": image})
        logger.info("< capture")
        return send_file(image_bytes, mimetype='application/octect-stream')
    

    def get_stack(self, nb_images: int):
        """Capture multiple images"""
        if not self.connected:
            return jsonify({"error": "Camera not connected"}), 400

        # Start acquisition
        self.platform.tc_camera_control.control(True)
        self._start_grabber()
        time.sleep(2)
        
        frame = [None] * nb_images
        for i in range(nb_images):
            frame[i] = self.grabber.Lock()
            self.grabber.Unlock()

        frame_out = np.array(frame).copy()
        
        # Stop acquisition
        grabbing_stats = self._get_grabbing_status()
        logger.info(f"Grabbing stats: {grabbing_stats}")
        self.platform.tc_camera_control.control(False)
        
        images = [Image.fromarray(np.asarray(frame_out[i])) for i in range(nb_images)]
        
        # Save multiple images as a multi-page TIFF in memory
        image_bytes = io.BytesIO()
        images[0].save(image_bytes, format='TIFF', save_all=True, append_images=images[1:])
        image_bytes.seek(0)
        
        return send_file(image_bytes, mimetype='application/octet-stream')

    def get_expo(self):
        return jsonify({"exposure_time": self.exposure_time})

    def set_expo(self):
        data = request.json
        self.exposure_time = data.get("exposure_time", self.exposure_time)
        return jsonify({"status": "Exposure time updated"})

    def get_gain(self):
        return jsonify({"gain": self.gain})

    def set_gain(self):
        data = request.json
        self.gain = data.get("gain", self.gain)
        return jsonify({"status": "Gain updated"})

    def get_fps(self):
        return jsonify({"fps": self.fps})

    def set_fps(self):
        data = request.json
        fps = data.get("fps", self.fps)
        if fps == 30 or fps == 60:
            self.fps = fps
            return jsonify({"status": "FPS recorded, updated at next acquisition start"})
        else:
            return jsonify({"error": "FPS must be 30 or 60"})

    def get_dyn(self):
        return jsonify({"dynamic_range": self.dynamic_range})

    def set_dyn(self):
        data = request.json
        self.dynamic_range = data.get("dyn", self.dynamic_range)
        return jsonify({"status": "Dynamic range recorded, updated at next acquisition start"})

    def _convert_on_board_sensor_volt(self):
        vref = 1.85
        hk_fpga: dict = {}
        hk_fpga['FPGA die temperature'] = self.platform.reg_camera_status.fpga_die_temperature.value * vref / -7.105 + 440.6
        hk_fpga['Sensor temperature'] = ((self.platform.reg_camera_status.sensor_temperature.value / 4096) * 2) * vref * -187.775 + 410.42

        hk_fpga['FPGA VCC'] = (self.platform.reg_camera_status.fpga_vcc.value / 4096) * vref * (2.5)
        hk_fpga['VCCIO0'] = (self.platform.reg_camera_status.fpga_vccio0.value / 4096) * vref * (2.5)
        hk_fpga['VCCIO1'] = (self.platform.reg_camera_status.fpga_vccio1.value / 4096) * vref * (2.5)
        hk_fpga['VCCAUX'] = (self.platform.reg_camera_status.fpga_vccaux.value / 4096) * vref * (2.5)
        hk_fpga['VCCIO4'] = (self.platform.reg_camera_status.fpga_vccio4.value / 4096) * vref
        hk_fpga['VM_2V75'] = (self.platform.reg_camera_status.fpga_vm_2v75.value / 4096) * vref * (2.75 / 0.86)
        hk_fpga['VM_5V'] = (self.platform.reg_camera_status.fpga_vm_5v.value / 4096) * vref * (5 / 1.21)
        hk_fpga['VM_3V75'] = (self.platform.reg_camera_status.fpga_vm_3v75.value / 4096) * vref * (3.75 / 1.17)
        hk_fpga['VM_VSK'] = (self.platform.reg_camera_status.fpga_vm_vsk.value / 4096) * vref * (3.75 / 1.17)

        status = self.platform.tc_camera_control.get_status()
        hk_fpga['External probe temperature 0'] = (status.temperature_measurements.external_temperature_0 / 4096) * 3.3
        hk_fpga['External probe temperature 1'] = (status.temperature_measurements.external_temperature_1 / 4096) * 3.3
        hk_fpga['External probe temperature 2'] = (status.temperature_measurements.external_temperature_2 / 4096) * 3.3
        hk_fpga['External probe temperature 3'] = (status.temperature_measurements.external_temperature_3 / 4096) * 3.3
        hk_fpga['External probe temperature 4'] = (status.temperature_measurements.external_temperature_4 / 4096) * 3.3
        hk_fpga['External probe temperature 5'] = (status.temperature_measurements.external_temperature_5 / 4096) * 3.3
        return hk_fpga

    def get_temp(self):
        msg = self.get_temp_data()
        return jsonify(msg)

    def get_temp_data(self):
        sensor_all = self._convert_on_board_sensor_volt()
        return {
            "internal_temperature": {
                "unit": "Volts"
            },
            "elec_sensors": {
                "temp_sensor": sensor_all['FPGA die temperature'],
                "temp_fpga": sensor_all['FPGA die temperature'],
                "FPGA VCC": sensor_all['FPGA VCC'],
                "VCCIO0": sensor_all['VCCIO0'],
                "VCCIO1": sensor_all['VCCIO1'],
                "VCCAUX": sensor_all['VCCAUX'],
                "VCCIO4": sensor_all['VCCIO4'],
                "VM_2V75": sensor_all['VM_2V75'],
                "VM_5V": sensor_all['VM_5V'],
                "VM_3V75": sensor_all['VM_3V75'],
                "VM_VSK": sensor_all['VM_VSK']
            },
            "housing_sensors": {
                "temperature_sensor_0": sensor_all['External probe temperature 0'],
                "temperature_sensor_1": sensor_all['External probe temperature 1'],
                "temperature_sensor_2": sensor_all['External probe temperature 2'],
                "temperature_sensor_3": sensor_all['External probe temperature 3'],
                "temperature_sensor_4": sensor_all['External probe temperature 4'],
                "temperature_sensor_5": sensor_all['External probe temperature 5']
            }
        }

    def get_firm(self):
        return jsonify({"firmware_version": self.firmware_version})

    def get_shutter(self):
        shutter_status = self.platform.tc_camera_control.get_status().camera_state.shutter_enabled
        if shutter_status:
            self.shutter_status = "On"
        else:
            self.shutter_status = "Off"
        return jsonify({"shutter": self.shutter_status})

    def set_shutter(self):
        data = request.json
        self.shutter_status = data.get("shutter", self.shutter_status)
        if self.shutter_status == 'On':
            shutter_state = True
        else:
            shutter_state = False
        self.platform.tc_camera_control.shutter_control(shutter_state)
        return jsonify({"status": "Shutter updated"})

    def version(self):
        return jsonify({"wrapper_version": self.wrapper_version})

    def clear_mem(self):
        self.memory.clear()
        return jsonify({"status": "Not implemented"})

    def get_params(self):
        return jsonify({
            "exposure_time": self.exposure_time,
            "gain": self.gain,
            "fps": self.fps,
            "dynamic_range": self.dynamic_range,
            "temperature": self.get_temp_data(),
            "firmware_version": self.firmware_version,
            "wrapper_version": self.wrapper_version
        })

camera = CameraServer()

# Define API routes
app.add_url_rule('/command/start', 'start', camera.start, methods=['POST'])
app.add_url_rule('/command/stop', 'stop', camera.stop, methods=['POST'])
app.add_url_rule('/command/capture', 'capture', camera.capture, methods=['GET'])
app.add_url_rule('/command/get_stack/<int:nb_images>', 'get_stack', camera.get_stack, methods=['GET'])
app.add_url_rule('/param/expo', 'get_expo', camera.get_expo, methods=['GET'])
app.add_url_rule('/param/expo', 'set_expo', camera.set_expo, methods=['POST'])
app.add_url_rule('/param/gain', 'get_gain', camera.get_gain, methods=['GET'])
app.add_url_rule('/param/gain', 'set_gain', camera.set_gain, methods=['POST'])
app.add_url_rule('/param/fps', 'get_fps', camera.get_fps, methods=['GET'])
app.add_url_rule('/param/fps', 'set_fps', camera.set_fps, methods=['POST'])
app.add_url_rule('/param/dyn', 'get_dyn', camera.get_dyn, methods=['GET'])
app.add_url_rule('/param/dyn', 'set_dyn', camera.set_dyn, methods=['POST'])
app.add_url_rule('/param/temp', 'get_temp', camera.get_temp, methods=['GET'])
app.add_url_rule('/param/firm', 'get_firm', camera.get_firm, methods=['GET'])
app.add_url_rule('/param/shutter', 'get_shutter', camera.get_shutter, methods=['GET'])
app.add_url_rule('/param/shutter', 'set_shutter', camera.set_shutter, methods=['POST'])
app.add_url_rule('/param/version', 'version', camera.version, methods=['GET'])
app.add_url_rule('/param/mem', 'clear_mem', camera.clear_mem, methods=['DELETE'])
app.add_url_rule('/param/params', 'params', camera.get_params, methods=['GET'])

###############################################
### MAIN
###############################################
if __name__ == "__main__":
        app.run(host="0.0.0.0", port=5000, debug=True)
