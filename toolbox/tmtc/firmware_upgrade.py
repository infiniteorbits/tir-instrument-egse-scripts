from toolbox.tmtc.base_service import BaseService
from toolbox.tmtc.generic_command import TmtcGenericReadWrite
from toolbox.framer import SVCCode, uint8_t

class TmtcFirmwareUpgrade(BaseService):

    def __init__(self, framer):
        self.generic_read_write = TmtcGenericReadWrite(framer)
        super().__init__(framer)

    def unlock(self) -> None:
        self._base_tc_transaction(
            SVCCode.tc_fw_upgr_unlock, bytes(), 0
        )

    def lock(self) -> None:
        self._base_tc_transaction(
            SVCCode.tc_fw_upgr_lock, bytes(), 0
        )
    
    def read(self, offset: int, size: int) -> tuple[int, bytes]:
        if size > 128:
            raise ValueError("Read size must be less or equal to 128 bytes")
        return self.generic_read_write.read(SVCCode.tc_fw_upgr_read, offset, size)
        
    
    def write(self, offset: int, data: bytes) -> int:
        if len(data) > 128:
            raise ValueError("Data length must be less or equal to 128 bytes")
        return self.generic_read_write.write(SVCCode.tc_fw_upgr_write, offset, data)
    
    def validate(self, offset: int, bytes_count: int, crc: int) -> None:
        if bytes_count < 1:
            raise ValueError("Byte count must be greater than 0")
        
        if bytes_count > 4096:
            raise ValueError("Byte count must be less or equal to 4096")

        timeout = self._framer.serial_dev.timeout
        self._framer.serial_dev.timeout = 5
        self._base_tc_transaction(
            SVCCode.tc_fw_upgr_validate, uint8_t(offset, 32) + uint8_t(bytes_count, 16) + uint8_t(crc, 16),
            response_size=0
        )
        self._framer.serial_dev.timeout = timeout
        
    def erase(self) -> None:
        """
        This command allows to erase the firmware area memory setting all content to 0. 
        This command is equivalent to send lots of Write commands full of 0’s making it a much faster alternative.
        The command shall be used prior to a firmware update. The FPGA may not boot if not done.
        """
        timeout = self._framer.serial_dev.timeout
        self._framer.serial_dev.timeout = 100
        self._base_tc_transaction(
            SVCCode.tc_fw_upgr_erase, bytes(), 0
        )
        self._framer.serial_dev.timeout = timeout