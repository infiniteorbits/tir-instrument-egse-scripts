from dataclasses import dataclass
from toolbox.tmtc.base_service import BaseService
from toolbox.framer import SVCCode

class HealthSummary():
    firmware_memory_error: bool
    user_memory_error: bool
    video_adc_error: bool
    sensor_error: bool
    lpddr4_error: bool
    psync_pll_error: bool
    camera_link_error: bool

    def is_error_free(self) -> bool:
        """
            Returns:
                bool: True if no error is detected, False otherwise.
        """
        return not (self.firmware_memory_error or self.user_memory_error or self.video_adc_error or self.sensor_error or self.lpddr4_error)

class CameraState():
    acquisition_enabled: bool
    shutter_enabled: bool

class TemperatureMeasurements():
    external_temperature_0: int
    external_temperature_1: int
    external_temperature_2: int
    external_temperature_3: int
    external_temperature_4: int
    external_temperature_5: int
    sensor_temperature: int
    fpga_die_temperature: int

class PowerMeasurements():
    i_5v_camera: int # Current consumed on the 5V camera power supply
    i_shutter: int # Shutter current


class CameraControlStatus():
    health_summary: HealthSummary
    camera_state: CameraState
    temperature_measurements: TemperatureMeasurements
    power_measurements: PowerMeasurements



class TmtcCameraControl(BaseService):
    def get_status(self) -> CameraControlStatus:
        
        camera_control_status = CameraControlStatus()

        frame = self._base_tc_transaction(
            SVCCode.tc_control_get_status, bytes(), 2+(8*2)+(2*2) # 8 bits for health summary, 8 *16 bits for temperature measurements, 2 * 16 bits for power measurements
        )

        byte_health = frame.svc_data[0]
        byte_status = frame.svc_data[1]
        byte_temperature = frame.svc_data[2:18]
        byte_power = frame.svc_data[18:22]

        temperature_measurement = TemperatureMeasurements()
        temperature_measurement.external_temperature_0 = int.from_bytes(byte_temperature[0:2], byteorder='little', signed=True)
        temperature_measurement.external_temperature_1 = int.from_bytes(byte_temperature[2:4], byteorder='little', signed=True)
        temperature_measurement.external_temperature_2 = int.from_bytes(byte_temperature[4:6], byteorder='little', signed=True)
        temperature_measurement.external_temperature_3 = int.from_bytes(byte_temperature[6:8], byteorder='little', signed=True)
        temperature_measurement.external_temperature_4 = int.from_bytes(byte_temperature[8:10], byteorder='little', signed=True)
        temperature_measurement.external_temperature_5 = int.from_bytes(byte_temperature[10:12], byteorder='little', signed=True)
        temperature_measurement.sensor_temperature = int.from_bytes(byte_temperature[12:14], byteorder='little', signed=True)
        temperature_measurement.fpga_die_temperature = int.from_bytes(byte_temperature[14:16], byteorder='little', signed=True)
        camera_control_status.temperature_measurements = temperature_measurement

        power_measurement = PowerMeasurements()
        power_measurement.i_5v_camera = int.from_bytes(byte_power[0:2], byteorder='little', signed=True)
        power_measurement.i_shutter = int.from_bytes(byte_power[2:4], byteorder='little', signed=True)
        camera_control_status.power_measurements = power_measurement

        health_summary = HealthSummary()
        health_summary.firmware_memory_error = bool(byte_health & 0b00000001)
        health_summary.user_memory_error = bool(byte_health & 0b00000010)
        health_summary.video_adc_error = bool(byte_health & 0b00000100)
        health_summary.sensor_error = bool(byte_health & 0b00001000)
        health_summary.lpddr4_error = bool(byte_health & 0b00010000)
        health_summary.psync_pll_error = bool(byte_health & 0b00100000)
        health_summary.camera_link_error = bool(byte_health & 0b01000000)
        camera_control_status.health_summary = health_summary
        
        camera_state = CameraState()
        camera_state.acquisition_enabled = bool(byte_status & 0b00000001)
        camera_state.shutter_enabled = bool(byte_status & 0b00000010)
        camera_control_status.camera_state = camera_state

        return camera_control_status

    def control(self, enable: bool) -> None:
        enable = 1 if enable else 0
        timeout = self._framer.serial_dev.timeout
        self._framer.serial_dev.timeout = 5
        self._base_tc_transaction(
            SVCCode.tc_control_acq_control, enable.to_bytes(1), 0
        )
        self._framer.serial_dev.timeout = timeout

    def shutter_control(self, close: bool) -> None:
        close = 1 if close else 0
        self._base_tc_transaction(
            SVCCode.tc_control_shutter_control, close.to_bytes(1), 0
        )

    def trigger_acquisition(self) -> None:
        self._base_tc_transaction(
            SVCCode.tc_control_trigger_acquisition, bytes(), 0
        )

    def reset(self) -> None:
        self._base_tc_transaction(
            SVCCode.tc_control_reset, bytes(), 0
        )