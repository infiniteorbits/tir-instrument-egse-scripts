"""
Define the CameraBaseLX class
This base class acts as an interface for camera classes
It defines the methods that all camera classes muts implement

source: QADE-FO-LX-3063 Requirement for camera.xlsx

"""
import numpy as np

class CameraBaseLX():

  def start(self):
    """Connect to the camera"""
    pass

  def stop(self):
    """Disconnect from the camera"""
    pass

  def capture(self)-> np.array:
    """Single Shot Mode: Capturing individual images one after one."""
    return None

  def get_stack(self, nb_images: int) -> np.array:
    """Grab Stack Mode: Grab nb_images images at full FPS and then return them."""
    return []

  def get_expo(self) -> int:
    """Get the exposure time in ms"""
    return -1

  def set_expo(self, exposure_time_ms: int):
    """Set the exposure time in ms"""
    pass

  def get_gain(self) -> int:
    """Get the gain"""
    return -1

  def set_gain(self, gain: int):
    """Set the gain"""
    pass

  def get_fps(self) -> int:
    """Get the frames per second"""
    return -1

  def set_fps(self, fps: int):
    """Set the frames per second"""
    pass

  def get_dyn(self) -> int:
    """Get the dynamic range (bit)"""
    return -1

  def set_dyn(self, dyn: int):
    """Set the dynamic range (bit)"""
    pass

  def get_temp(self) -> float:
    """Get the temperature"""
    return -1

  def get_firm(self) -> str:
    """Get the firmware version"""
    return None

  def version(self) -> str:
    """Get the python wrapper version"""
    return None

  def clear_mem(self):
    """Clear the memory"""
    pass

  def get_param(self) -> dict:
    """Get all the parameters"""
    return {}

