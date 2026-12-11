from toolbox.tmtc.base_service import BaseService
from toolbox.tmtc.generic_command import TmtcGenericReadWrite
from toolbox.framer import SVCCode
from toolbox.utils.utils import check_offset_mult_4


class TmtcCameraConfig(BaseService):
    generic_read_write: TmtcGenericReadWrite

    def __init__(self, framer):
        self.generic_read_write = TmtcGenericReadWrite(framer)
        super().__init__(framer)
        
    def read(self, offset: int, size: int) -> tuple[int, bytes]:
        return self.generic_read_write.read(SVCCode.tc_config_read, check_offset_mult_4(offset) & 0xFFFFFFFF, size)

    def write(self, offset: int, data: bytes) -> int:
        if len(data) % 4 !=0:
            raise ValueError("Data length must be a multiple of 4 bytes")
        return self.generic_read_write.write(SVCCode.tc_config_write, check_offset_mult_4(offset) & 0xFFFFFFFF, data)

    def set_predefined_config(self, index: int) -> None:
        return self._base_tc_transaction(
            SVCCode.tc_config_set_predefined, index.to_bytes(1), 0
        )