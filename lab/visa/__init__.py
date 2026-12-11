from .instrument import Instrument, InstrumentError, InstrumentChannels, InstrumentControlMode
from .power_supplies import PowerSupply
from .power_supplies.hmp import Hmp2020, Hmp2030, Hmp4040

from . import _version
__version__ = _version.get_versions()['version']
