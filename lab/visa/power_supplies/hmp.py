from lab.visa import InstrumentChannels
from . import PowerSupply, PowerSupplyChannel
from typing import List, Tuple
from lab.visa.property import Property


class ArbitrarySequence:
    def __init__(self, power_supply: 'HmpSeries'):
        self.__power_supply = power_supply

    def clear(self):
        self.__power_supply._write("ARB:CLEAR 1")

    def set_data(self, data: List[Tuple[float, float, float]]):
        """
        List of 128 <Voltage, Current, Duration> data points
        """
        if len(data) != 128:
            raise ValueError("Data must contain 128 data points")

        data_str = ",".join(f"{v:.2f},{i:.2f},{d:.2f}" for v, i, d in data)
        self.__power_supply._write(f"ARB:DATA {data_str}")

    def transfer(self, channel: int):
        self.__power_supply._write(f"ARB:TRAN {channel}")


class HmpSeriesChannel(PowerSupplyChannel):

    class Fuse:
        def __init__(self, channel):
            self.__channel = channel

        @property
        def enabled(self):
            return self.__channel._select_and_query("FUSE?") == "1"

        @enabled.setter
        def enabled(self, state: bool):
            self.__channel._select_and_write(f"FUSE {'ON' if state else 'OFF'}")

        @property
        def delay(self):
            return float(self.__channel._select_and_query("FUSE:DEL?"))

        @delay.setter
        def delay(self, delay: float):
            self.__channel._select_and_write(f"FUSE:DEL {delay}")

        @property
        def has_tripped(self):
            return self.__channel._select_and_query("FUSE:TRIP?") == "1"

    def __init__(self, power_supply: PowerSupply, channel: int):
        super().__init__(power_supply, channel)
        self.__fuse = HmpSeriesChannel.Fuse(self)

    @property
    def fuse(self):
        return self.__fuse

    @property
    def sequence_repeat(self):
        return self.power_supply._write(f"ARB:REP? {self.channel}")

    @sequence_repeat.setter
    def sequence_repeat(self, repeat: int):
        self._select_and_write(f"ARB:REP {repeat}")

    def start_sequence(self):
        self.power_supply._write(f"ARB:STAR {self.channel}")


class HmpSeries(PowerSupply[HmpSeriesChannel]):
    def __init__(self, resource, channel_count):
        super().__init__(resource)
        self.channels = InstrumentChannels(self, channel_count, HmpSeriesChannel)
        self.arbitrary_sequence = ArbitrarySequence(self)


class Hmp2020(HmpSeries):
    def __init__(self, resource):
        super().__init__(resource, 2)


class Hmp2030(HmpSeries):
    def __init__(self, resource):
        super().__init__(resource, 3)


class Hmp4040(HmpSeries):
    def __init__(self, resource):
        super().__init__(resource, 4)
