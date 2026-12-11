from typing import Tuple
from lab.visa import Instrument, InstrumentChannels
from lab.visa.property import Property
import logging

logger = logging.getLogger(__name__)


class PowerSupply[ChannelType](Instrument):
    
    channels: "InstrumentChannels[ChannelType]"

    def __init__(self, resource):
        super().__init__(resource)
    
    @property
    def selected_channel(self):
        return int(self._query("INST:NSEL?"))

    @selected_channel.setter
    def selected_channel(self, channel):
        self._write(f"INST:NSEL {channel}")
        
    output_enabled = Property("OUTP:GEN", bool)


class PowerSupplyChannel:

    def __init__(self, power_supply: PowerSupply, channel: int):
        self.power_supply = power_supply
        self.channel = channel

    def __select_this_channel(self):
        self.power_supply.selected_channel = self.channel
        
    def _select_and_write(self, command: str):
        self.__select_this_channel()
        self.power_supply._write(command)

    def _select_and_query(self, command: str) -> str:
        self.__select_this_channel()
        return self.power_supply._query(command)

    @property
    def enabled(self) -> bool:
        return self._select_and_query("OUTP:SEL?") == "ON"

    @enabled.setter
    def enabled(self, state: bool):
        self._select_and_write(f"OUTP:SEL {'ON' if state else 'OFF'}")

    @property
    def voltage(self) -> float:
        return float(self._select_and_query("VOLT?"))
    
    @voltage.setter
    def voltage(self, volt: float):
        self._select_and_write(f"VOLT {volt}")
        
    @property
    def voltage_step(self):
        return float(self._select_and_query("VOLT:STEP?"))
    
    @voltage_step.setter
    def voltage_step(self, step=1):
        self._select_and_write(f"VOLT:STEP {step}")

    def increase_voltage(self):
        self._select_and_write("VOLT UP")

    def decrease_voltage(self):
        self._select_and_write("VOLT DOWN")

    @property
    def current(self) -> float:
        return float(self._select_and_query("CURR?"))

    @current.setter
    def current(self, current: float):
        self._select_and_write(f"CURR {current}")
        
    @property
    def current_step(self):
        return float(self._select_and_query("CURR:STEP?"))
    
    @current_step.setter
    def current_step(self, step=1):
        self._select_and_write(f"CURR:STEP {step}")
        
    def increase_current(self):
        self._select_and_write("CURR UP")
        
    def decrease_current(self):
        self._select_and_write("CURR DOWN")
        
    @property
    def voltage_and_current(self) -> Tuple[float, float]:
        answer = self._select_and_query("APPL?")
        values = answer.split(",")
        return float(values[0]), float(values[1])
    
    @voltage_and_current.setter
    def voltage_and_current(self, values: Tuple[float, float]):
        self._select_and_write(f"APPL {values[0]},{values[1]}")

    def measure_voltage(self) -> float:
        return float(self._select_and_query("MEAS?"))

    def measure_current(self) -> float:
        return float(self._select_and_query("MEAS:CURR?"))
