from toolbox.framer import Frame, Endpoint, SVCCode, BadResponseSizeException, \
    bytes_mask, uint32_t
from typing import Literal
from toolbox.tmtc.base_service import BaseService


class TmtcGenericReadWrite(BaseService):

    _dif: Literal[Endpoint.camera] = Endpoint.camera

    def read(self, svc_code : SVCCode,
             offset: int, size: int) -> tuple[int, bytes]:
        """Read a range of 8-bits of data.

        Register mapping with addresses coded on 32 bits.

        Args:
            offset (uint32_t): Start of address range.
            size ([1, 251]): Number of consecutive 8-bits values to read from the start address. 

        Returns:
            int: Start of address range.
            bytes: Bytestream of all read values.

        Raises:
            STSException, TimeoutError, BadSeqIdException, BadResponseSizeException
        """
        frame: Frame = self._base_tc_transaction(
            svc_code,
            bytes_mask([offset & 0xFF, (offset >> 8) & 0xFF, (offset >> 16) & 0xFF, (offset >> 24), size]),
            4 + size
            )

        return uint32_t(frame.svc_data[:4]), frame.svc_data[4:]

    def write(self, svc_code : SVCCode, offset: int, data: bytes) -> int:
        """Write the number of provided data bytes to the target memory map.

        Start at the provided 16 bit address offset. 

        Args:
            offset (uint32_t): Start of address range.
            data (bytes): bytestream to be written.

        Returns:
            int: Start of address range.

        Raises:
            STSException, TimeoutError, BadSeqIdException, BadResponseSizeException, ValueError
        """

        if len(data) < 1:
            raise ValueError("Data length must be greater than 0 bytes")

        if len(data) > 248:
            raise ValueError("Data length must be less or equal to 248 bytes")

        frame: Frame = self._base_tc_transaction(
            svc_code,
            bytes_mask([offset & 0xFF, (offset >> 8) & 0xFF, (offset >> 16) & 0xFF, (offset >> 24) & 0xFF]) + data,
            4
        )

        return uint32_t(frame.svc_data[:4])
