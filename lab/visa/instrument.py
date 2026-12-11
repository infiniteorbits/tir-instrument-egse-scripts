import logging
from pyvisa.resources import Resource
from enum import Enum
from typing import Callable

logger = logging.getLogger(__name__)


class InstrumentError(Exception):
    def __init__(self, code, message):
        self.code = code
        self.message = message
        super().__init__(message)

    def __str__(self):
        return f"{self.code}: {self.message}"


class InstrumentControlMode(Enum):
    local = "LOC"
    remote = "REM"
    remote_locked = "RWL"
    mixed = "MIX"
    preset = "PRES"
    unknown = "UNKNOWN"


class Instrument:

    def __init__(self, resource: Resource):
        self.__resource = resource
        self.__control_mode = InstrumentControlMode.unknown

    @property
    def resource(self):
        return self.__resource

    def _write(self, command: str, check_error=False):
        self.__resource.write(command)
        if check_error:
            self.throw_if_error()

    def _query(self, query: str, check_error=False) -> str:
        result = self.__resource.query(query).rstrip("\r\n")
        if check_error:
            self.throw_if_error()
        return result

    def _query_binary(self, command: str, check_error=False):
        result = self.__resource.query_binary_values(command, datatype="s")
        if check_error:
            self.throw_if_error()
        return bytes(result)

    def clear_status(self):
        self._write("*CLS")

    def wait(self):
        self._write("*WAI")

    def set_opc(self):
        self._write("*OPC")

    def wait_opc(self):
        self._query("*OPC?")

    def get_id(self):
        return self._query("*IDN?")

    def get_options(self):
        return self._query("*OPT?", check_error=True)

    def reset(self):
        self._write("*RST")

    def get_error(self) -> str:
        return self._query("SYST:ERR?")

    def throw_if_error(self):
        error = self.get_error()
        if error != '0,"No error"':
            code, message = error.split(",")
            raise InstrumentError(int(code), message.strip('"'))

    def save_setup(self, location: int):
        self._write(f"*SAV {location}")

    def restore_setup(self, location: int):
        self._write(f"*RCL {location}")

    def version(self):
        return self._query("SYST:VERS?")

    def beep(self):
        self._write("SYST:BEEP")

    @property
    def control_mode(self) -> InstrumentControlMode:
        return self.__control_mode

    @control_mode.setter
    def control_mode(self, mode: InstrumentControlMode):
        self.__control_mode = mode
        self._write(f"SYST:{mode.value}")


class InstrumentChannels[T]:
    def __init__(
        self,
        instrument: Instrument,
        channel_count: int,
        channel_factory: Callable[[Instrument, int], T],
    ):
        self.__instrument = instrument
        self.__channel_factory = channel_factory
        self.__channels = [None] * (channel_count + 1)

    def __getitem__(self, channel: int) -> T:
        if self.__channels[channel] is None:
            self.__channels[channel] = self.__channel_factory(
                self.__instrument, channel
            )
        return self.__channels[channel]

    def __len__(self):
        return len(self.__channels)

    def __iter__(self):
        return iter(self.__channels)

    def __set__(self, *_):
        raise AttributeError("can't set attribute")
