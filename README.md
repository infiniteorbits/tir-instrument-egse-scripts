# EGSE SW Scripts

The EGSE (Electrical Ground Support Equipment) software scripts are designed to facilitate the control and operation of TIR cameras and associated hardware. These scripts provide a streamlined interface for initializing and managing the camera, power supply, and frame grabber.

This repository includes tools for:
- Configuring and controlling the HMP2020 power supply.
- Managing the ImperX frame grabber for high-performance image acquisition.
- Establishing communication with the TIR camera via UART (serial communication).

## Requirements

The scripts have certain needs to run properly:
- Python in version 3.12.X
- A HMP2020 power supply (see configuration below)
- An ImperX frame grabber (with drivers and SDK installed correctly on the PC)
 
To configure the HMP2020:
- open the device manager
- look for the COM port appearing when the HMP2020 is connected to the PC
- in the config.py file, update the following string with the used COM port: "power_supply_port=ASRL14::INSTR"

The scripts automatically create the frame grabber COM port used on the Camera Link cable. The port number can be chosen abritrarily and set in the config.py file: "tmtc_com_port="COM3"

## Install

Using PowerShell in the root folder:
```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
```

## App

App is based on the Lambda-X library.
A config file is available in this folder to configure the COM port of the power supply and the camera UART.

## Example

The camera_control example shows the basic steps to use the DELTATEC toolbox to control the TIR camera.
Different steps are described:
- Initialize grabber
- COM port to TIR camera creation
- VISA device power supply creation
- TMTC serial connection creation
- Platform creation
- Power on the platform
- Camera configuration
- Frame grabbing start
- Getting frames in python
- Showing frames using opencv (with FPS counter)

A config file is available in this folder to configure the COM port of the power supply and the camera UART.

Note: As the scripts create the camera UART COM port, the configuration file specifies the wanted COM port number
i.e. not an existing one.


Run example:
```bash
cd example
python camera_control.py
```


The camera_to_file example is similar to the camera_control one except that it saves images to file instead of displaying them.

The camera_pattern_to_framelink_express example shows how to use the camera control without frame grabber and power supply control.
The sensor emulator test pattern is used in this example.
FrameLink Express COM port emulator tool shall be used to create the COM port for communication with the camera.
FrameLink Express application shall be used to display generated images.


The firmware upgrade example allows to upgrade the firmware of the camera.

## Grabber API

### Grabber import 

``` python
import toolbox.grabber.ImperxPyExt as imperx
```

### 1. `Start`
**Description:**  
Starts the frame grabbing process.

**Arguments:**  
- `width` (int): The width of the frame.  
- `height` (int): The height of the frame.  
- `bitdepth` (int): The bit depth of the frame.  
- `pattern` (string): The pattern to use. Possible values:  
  - `No` 
  - `CheckerBoardDualUnsync` 30 fps checkerboard pattern 
  - `CheckerBoardQuadUnsync` 60 fps checkerboard pattern 
  - `OneZeroToggleDualUnsync` 30 fps one zero toggle pattern
  - `OneZeroToggleQuadUnsync` 60 fps one zero toggle pattern
- `dump mode` (string): The dump mode. Possible values:  
  - `No`  
  - `Error`  
  - `All`  
- `dump file name` (string): The name and path of the dump file.  
- `buffer size in frame` (int): The size of the buffer in number of frames.  
- `enable viewer` (bool): Whether to enable the viewer.  
- `grabber config file` (string): The configuration file for the grabber.  
- `enable external processing` (bool): Whether to enable external processing (Allow getting frames in python).  
- `ignore last line` (bool): Whether to ignore the last line.
- `nb frame to ignore` (bool): Number of frames to ignore at start of the grabbing.

**Returns:**  
None.

---

### 2. `Stop`
**Description:**  
Stops the frame grabbing process.

**Returns:**  
A dictionary with the following keys:  
- `Status` (bool): The global status of the operation.  
- `RcvFrameCnt` (int): The number of received frames.  
- `LostFrameCnt` (int): The number of lost frames.  
- `AvgFrameRate` (float): The average frame rate.  
- `ErrFrameCnt` (int): The number of erroneous frames.  
- `UnsavedFrameCnt` (int): The number of unsaved frames.  

---

### 3. `GetStatusStats`
**Description:**
Gets status and statistics:
- Status is the same set of informations as returned by the Stop function.
- Statistics are informations extracted from the frame grabber with and without acquisition running.

**Arguments:**
None.

**Returns:**
A two-layer dictionary with the following keys:  
- `status`:
  - `Status` (bool): The global status of the status retrieval operation.  
  - `RcvFrameCnt` (int): The number of received frames.  
  - `LostFrameCnt` (int): The number of lost frames.  
  - `AvgFrameRate` (float): The average frame rate.  
  - `ErrFrameCnt` (int): The number of erroneous frames.  
  - `UnsavedFrameCnt` (int): The number of unsaved frames.  
- `statistics`:
  - `Status` (bool): The global status of the statistics retrieval operation.
  - `FrameRate` (int): Number of the frames received from the CameraLink interface during a 1 second period
  - `ClockRate` (int): The rate of the clocks received over the Camera Link interface
  - `Horiz` (int): Number of the pixels per lines as determined by the card's CameraLink interface
  - `Vert` (int): Number of the pixels per columns as determined by the card's CameraLink interface
  - `GrabRate` (int): Number of the frames acquired within a 1 second period
  - `GrabCount` (int): Number of the frames that have acquired since the last time this function has been called
  - `DropCount` (int): Number of dropped frames
  - `OverrunCount` (int): Number of frame grabber FIFO overruns

---


### 4. `Lock`
**Description:**  
Locks a frame for external processing. Only one frame can be locked at a time. External processing must be enabled during the `Start` call.

**Arguments:**  
None.

**Returns:**  
A `PyFrame` object containing the locked frame's data.

---

### 5. `Unlock`
**Description:**  
Unlocks the currently locked frame.

**Arguments:**  
None.

**Returns:**  
`None`.

---

### 6. `CreateComPort`
**Description:**  
Creates a virtual COM port for the frame grabber.

**Arguments:**  
- `com port id` (int): The ID of the COM port to create.

**Returns:**  
`True` if the COM port was successfully created, otherwise `False`.

---

### 7. `DeleteComPort`
**Description:**  
Deletes all virtual COM ports associated with the frame grabber.

**Arguments:**  
None.

**Returns:**  
`True` if the COM ports were successfully deleted, otherwise `False`.


### 8. Usage

For more information, see usage in example/camera_control.py



