import os
from pathlib import Path
from threading import Thread, Event
from toolbox.platform import Platform
import logging
import csv
from datetime import datetime
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')

logger = logging.getLogger(__name__)

class HKMonitoring:
    def __init__(self, platform: Platform, test_results: Path):
        self.platform = platform
        self.test_results = test_results
        self.stop_hk_monitoring: Event = Event()

    def start(self):
        self.hk_monitoring_thread = Thread(target=hk_monitoring_thread, args=(
            self.stop_hk_monitoring, self.platform, self.test_results))
        self.hk_monitoring_thread.start()

    def stop(self):
        self.stop_hk_monitoring.set()
        self.hk_monitoring_thread.join()

def measure_hk_fpga(platform_nominal : Platform, log : bool = True):
    vref = 1.862
    hk_fpga: dict = {}

    hk_fpga['FPGA die temperature'] = platform_nominal.reg_camera_status.fpga_die_temperature.value * vref / -7.105 + 440.6
    hk_fpga['FPGA VCC'] = (platform_nominal.reg_camera_status.fpga_vcc.value / 4096) * vref * (2.5)
    hk_fpga['VCCIO0'] = (platform_nominal.reg_camera_status.fpga_vccio0.value / 4096) * vref * (2.5)
    hk_fpga['VCCIO1'] = (platform_nominal.reg_camera_status.fpga_vccio1.value / 4096) * vref * (2.5)
    hk_fpga['VCCAUX'] = (platform_nominal.reg_camera_status.fpga_vccaux.value / 4096) * vref * (2.5)
    hk_fpga['Sensor temperature'] = ((platform_nominal.reg_camera_status.sensor_temperature.value / 4096) * 2) * vref * -187.775 + 410.42
    hk_fpga['VCCIO4'] = (platform_nominal.reg_camera_status.fpga_vccio4.value / 4096) * vref
    hk_fpga['VM_2V75'] = (platform_nominal.reg_camera_status.fpga_vm_2v75.value / 4096) * vref * (2.75 / 0.86)
    hk_fpga['VM_5V'] = (platform_nominal.reg_camera_status.fpga_vm_5v.value / 4096) * vref * (5 / 1.21)
    hk_fpga['VM_3V75'] = (platform_nominal.reg_camera_status.fpga_vm_3v75.value / 4096) * vref * (3.75 / 1.17)
    hk_fpga['VM_VSK'] = (platform_nominal.reg_camera_status.fpga_vm_vsk.value / 4096) * vref * (3.75 / 1.17)

    if log:
        for key, value in hk_fpga.items():
            logger.info(f"{key} = {value}")

    return hk_fpga

def hk_get_status(platform : Platform, log : bool = True) -> dict:
    values : dict = {}
    status = platform.tc_camera_control.get_status()
    values["external_temperature_0"]=status.temperature_measurements.external_temperature_0
    values["external_temperature_1"]=status.temperature_measurements.external_temperature_1
    values["external_temperature_2"]=status.temperature_measurements.external_temperature_2
    values["external_temperature_3"]=status.temperature_measurements.external_temperature_3
    values["external_temperature_4"]=status.temperature_measurements.external_temperature_4
    values["external_temperature_5"]=status.temperature_measurements.external_temperature_5
    values["sensor_temperature"]=status.temperature_measurements.sensor_temperature
    values["fpga_die_temperature"]=status.temperature_measurements.fpga_die_temperature
    values["i_5v_camera"]=status.power_measurements.i_5v_camera
    values["i_shutter"]=status.power_measurements.i_shutter
    if log:
        for key, value in values.items():
            logger.info(f"{key} = {value}")
    return values


def hk_monitoring_thread(stop_poll_hk: Event, platform: Platform, test_results: Path):
    fieldnames = []
    
    fieldnames=[
            'Timestamp', 'FPGA die temperature', 'FPGA VCC', 'VCCIO0', 'VCCIO1', 'VCCAUX',
            'Sensor temperature', 'VCCIO4', 'VM_2V75', 'VM_5V', 'VM_3V75', 'VM_VSK',
            'external_temperature_0', 'external_temperature_1', 'external_temperature_2',
            'external_temperature_3', 'external_temperature_4', 'external_temperature_5',
            'sensor_temperature', 'fpga_die_temperature', 'i_5v_camera', 'i_shutter']

    data : dict = {}
    full_data = []

    with open(test_results / 'measure.csv', 'w', newline='') as csvfile:
        writer = csv.DictWriter(csvfile, delimiter=';', fieldnames=fieldnames)
        writer.writeheader()
        while not stop_poll_hk.wait(timeout=1):
            data = measure_hk_fpga(platform, log=False)
            data.update(hk_get_status(platform, log=False))
            data['Timestamp'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
            writer.writerow(data)
            full_data.append(data)
    
    generate_graphs_from_list(full_data, test_results / 'graphs')

def generate_graphs_from_list(data_list, output_folder : Path):
    """
    Generate graphs from a list of dictionaries and save them in the specified output folder.

    Args:
        data_list (list): A list of dictionaries where each dictionary represents a row of data.
        output_folder (str): The folder where the graphs will be saved.
    """
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # Organize data into columns
    data = {}
    for row in data_list:
        for key, value in row.items():
            if key not in data:
                data[key] = []
            data[key].append(value)

    # Convert Timestamps to seconds since the start
    timestamps = [datetime.strptime(ts, "%Y-%m-%d %H:%M:%S.%f") for ts in data['Timestamp']]
    start_time = timestamps[0]
    data['Timestamp'] = [(ts - start_time).total_seconds() for ts in timestamps]

    for field in data:
        if field == 'Timestamp':
            continue

        plt.figure(figsize=(10, 6))
        plt.plot(data['Timestamp'], data[field], marker='o', label=field)
        plt.xlabel('Time (seconds)')
        plt.ylabel(field)
        plt.title(f'{field} over Time')
        plt.tight_layout()
        plt.savefig(os.path.join(output_folder, f'{field}.png'))
        plt.close()