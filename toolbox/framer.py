import logging

from functools import reduce
from dataclasses import dataclass
from enum import Enum
from serial import Serial
from toolbox.frame_buffer import FrameBuffer
from struct import Struct
from threading import Lock

logger = logging.getLogger(__name__)


class Endpoint(int, Enum):
    platform = 0
    camera = 1


_SOF = 0x5A
_SVC_DATA_OFFSET = 3
_HEADER_SIZE = 4
_PAYLOAD_MAX_SIZE = 255
_FRAME_MAX_SIZE = _HEADER_SIZE + _PAYLOAD_MAX_SIZE + 1

_uint16_t_struct = Struct('<H')
_uint32_t_struct = Struct('<I')
_uint64_t_be_struct = Struct('>Q')
_uint64_t_le_struct = Struct('<Q')


def uint16_t(val: bytes) -> int:
    return _uint16_t_struct.unpack(val)[0]


def uint24_t(val: bytes) -> int:
    return _uint32_t_struct.unpack(val + b'\0')[0]


def uint32_t(val: bytes) -> int:
    return _uint32_t_struct.unpack(val)[0]


def uint64_t(val: bytes) -> int:
    return _uint64_t_le_struct.unpack(val)[0]

def bytes_to_uint8_t(val:bytes) -> int:
    return int.from_bytes(val, 'little')

def uint8_t(val: int, size: int) -> bytes:
    if size == 8 and val < 0x0000_0100:
        return bytes([val])
    if size == 16 and val < 0x0001_0000:
        return _uint16_t_struct.pack(val)
    elif size == 24 and val < 0x0100_0000:
        return _uint32_t_struct.pack(val)[:3]
    elif size == 32 and val < 0x0000_0001_0000_0000:
        return _uint32_t_struct.pack(val)
    elif size == 64 and val < 0x0000_0000_0000_0001_0000_0000_0000_0000:
        return _uint64_t_le_struct.pack(val)
    raise ValueError(
        f'Invalid size :"{size}" or value: "{hex(val)}" doesn\'t match size.')


class SvcIds(int, Enum):
    camera_config = 0
    camera_control = 1
    firmware_upgrade = 8
    user_nv_memory = 9
    reserved_15 = 15


class CameraConfigFctIds(int, Enum):
    read = 0
    write = 1
    set_predefined = 2


class CameraControlFctIds(int, Enum):
    get_status = 0
    acquisition_control = 1
    shutter_control = 2
    trigger_acquisition = 3
    reset = 15


class FirmwareUpgradeFctIds(int, Enum):
    unlock = 0
    lock = 1
    read = 2
    write = 3
    validate = 4
    erase = 5


class UserNVMemoryFctIds(int, Enum):
    unlock = 0
    lock = 1
    read = 2
    write = 3
    validate = 4

class SVCCode(tuple[int, int], Enum):
    """Service code of each TC.

    tc_name = (fct_id, svc_id)
    """
    tc_config_read = (CameraConfigFctIds.read, SvcIds.camera_config)
    tc_config_write = (CameraConfigFctIds.write, SvcIds.camera_config)
    tc_config_set_predefined = (CameraConfigFctIds.set_predefined, SvcIds.camera_config)
    tc_control_get_status = (CameraControlFctIds.get_status, SvcIds.camera_control)
    tc_control_acq_control = (CameraControlFctIds.acquisition_control, SvcIds.camera_control)
    tc_control_shutter_control = (CameraControlFctIds.shutter_control, SvcIds.camera_control)
    tc_control_trigger_acquisition = (CameraControlFctIds.trigger_acquisition, SvcIds.camera_control)
    tc_control_reset = (CameraControlFctIds.reset, SvcIds.camera_control)
    tc_fw_upgr_unlock = (FirmwareUpgradeFctIds.unlock, SvcIds.firmware_upgrade)
    tc_fw_upgr_lock = (FirmwareUpgradeFctIds.lock, SvcIds.firmware_upgrade)
    tc_fw_upgr_read = (FirmwareUpgradeFctIds.read, SvcIds.firmware_upgrade)
    tc_fw_upgr_write = (FirmwareUpgradeFctIds.write, SvcIds.firmware_upgrade)
    tc_fw_upgr_validate = (FirmwareUpgradeFctIds.validate, SvcIds.firmware_upgrade)
    tc_fw_upgr_erase = (FirmwareUpgradeFctIds.erase, SvcIds.firmware_upgrade)
    tc_user_nv_mem_unlock = (UserNVMemoryFctIds.unlock, SvcIds.user_nv_memory)
    tc_user_nv_mem_lock = (UserNVMemoryFctIds.lock, SvcIds.user_nv_memory)
    tc_user_nv_mem_read = (UserNVMemoryFctIds.read, SvcIds.user_nv_memory)
    tc_user_nv_mem_write = (UserNVMemoryFctIds.write, SvcIds.user_nv_memory)
    tc_user_nv_mem_validate = (UserNVMemoryFctIds.validate, SvcIds.user_nv_memory)

class STSCode(int, Enum):
    success = 0x00
    not_implemented = 0x01
    internal_error = 0x02

    invalid_size = 0x40
    invalid_argument = 0x41
    invalid_access = 0x42

    fw_memory_access_locked = 0x80
    fw_memory_busy = 0x81
    fw_memory_unavailable = 0x82
    fw_validation_error = 0x83
    
    user_memory_access_locked = 0x90
    user_memory_busy = 0x91
    user_memory_unavailable = 0x92
    user_validation_error = 0x93
      
    deltatec_cmd = 0xA0


class STSException(Exception):
    """Error returned by Camera."""
    __sts_messages: dict[STSCode, str] = {
        STSCode.success: 'Success',
        STSCode.not_implemented: 'SvcCode is not implemented.',
        STSCode.internal_error: 'SvcCode has lead to an internal error.',
        STSCode.invalid_size: 'Payload has an unexpected size.',
        STSCode.invalid_argument: 'Parameter has an invalid value.',
        STSCode.invalid_access: 'Requested action is invalid for the specified register.',
        STSCode.fw_memory_access_locked: 'Firmware memory access has not been unlocked.',
        STSCode.fw_memory_busy: 'The firmware memory is busy with a previous operation, retry later.',
        STSCode.fw_memory_unavailable: 'Failure during the operation to the firmware memory or memory not detected an initialization.',
        STSCode.fw_validation_error: 'Computed checksum from firmware memory content does not match the provided expected checksum.',
        STSCode.user_memory_access_locked: 'User memory access has not been unlocked.',
        STSCode.user_memory_busy: 'The user memory is busy with a previous operation, retry later.',
        STSCode.user_memory_unavailable: 'Failure during the operation to the user memory or memory not detected an initialization.',
        STSCode.user_validation_error: 'Computed checksum from user memory content does not match the provided expected checksum.',
        STSCode.deltatec_cmd: 'Deltatec internal commands.',
    }

    def __init__(self, code: STSCode) -> None:
        self.code: STSCode = code
        super().__init__(
            f'Camera responded with error code "{self.code}":\n    {STSException.__sts_messages[self.code]}')


class BadSeqIdException(Exception):
    def __init__(self, expected: int, received: int) -> None:
        super().__init__(
            f'Mismatch between sent sequence id: "{expected}", and received sequence id: "{received}"'
        )


class BadResponseSizeException(Exception):
    def __init__(self, expected: int, received: int) -> None:
        super().__init__(
            f'Received SVC data with an unexpected size: expected = "{expected}", received = "{received}"'
        )


def xor_bytes(l: bytes) -> int:
    if len(l) > 0:
        return reduce(lambda i, j: int(i) ^ int(j), l)
    return 0


def bytes_mask(l: list[int]) -> bytes:
    return bytes([x & 0xFF for x in l])


def pretty_hex_list(l: list[int] | bytes, size: int = 2) -> str:
    return '[{}]'.format(', '.join(hex(x)[2:].zfill(size) for x in l))


@dataclass
class Frame:
    dif: Endpoint
    sif: Endpoint
    seq_id: int
    fct_id: int
    svc_id: int
    svc_data: bytes

    sts_code: int
    payload_len: int | None
    header_crc: int | None
    crc: int | None

    def __post_init__(self) -> None:
        self.route = self.sif << 4 | self.dif
        if self.payload_len is None:
            self.payload_len = len(self.svc_data) + _SVC_DATA_OFFSET - 1
        if self.header_crc is None:
            self.header_crc = _SOF ^ self.route ^ self.payload_len

        self.svc_code = self.svc_id << 4 | self.fct_id
        if self.crc is None:
            self.crc = self.seq_id ^ self.svc_code ^ self.sts_code ^ xor_bytes(
                self.svc_data)

        if len(self.svc_data) > _PAYLOAD_MAX_SIZE - _SVC_DATA_OFFSET + 1:
            raise ValueError(
                f'Frame svc_data size: "{len(self.svc_data)}" must be <= "{_PAYLOAD_MAX_SIZE - _SVC_DATA_OFFSET + 1}"'
            )
        self.__raw = bytes_mask(
            (
                [_SOF, self.route, self.payload_len, self.header_crc] +
                [self.seq_id, self.svc_code, self.sts_code] + list(self.svc_data) +
                [self.crc]
            )
        )

    def get_raw(self) -> bytes:
        return self.__raw

    def __repr__(self) -> str:
        return pretty_hex_list(self.__raw)


class BadCRC(Exception):
    def __init__(self, expected: int, received: int):
        self.expected = expected
        self.received = received


class BadPayloadLen(Exception):
    def __init__(self, received: int):
        self.received = received


class Framer:
    """Low-level interface to the framer.

    Allows to end multiple consecutive TM/TC requests 
    before reception of the responses.
    """

    serial_dev: Serial
    __out_buffer: bytearray
    __seq_id_auto_inc: int = 0
    __transaction_lock: Lock = Lock()

    def __init__(self, serial_dev) -> None:
        self.serial_dev = serial_dev
        self.__out_buffer = bytearray()
        self.__in_buffer = FrameBuffer(self.serial_dev, _FRAME_MAX_SIZE)

    def base_tc_transaction(
        self, dif: Endpoint, sif: Endpoint, seq_id: int | None, fct_id: int, svc_id: int, svc_data: bytes,
        sts_code: int = 0, payload_len: int | None = None, header_crc: int | None = None, crc: int | None = None,
        throw_sts: bool = True,
    ) -> Frame:
        """Send a TC and wait for its response.

        Args:
            dif (uint4_t): Destination Interface ID.
            sif (uint4_t): Source interface ID.
            seq_id (uint8_t | None): Arbitrary number. If None, uses auto increment.
            fct_id (uint4_t): Function identifier.
            svc_id (uint4_t): Service identifier.
            svc_data (bytes): Required data for the requested service and function.
            sts_code (uint8_t, optional): Invalid return status code. Defaults to 0.
            payload_len (uint8_t | None, optional): Invalid payload length. Defaults to None.
            header_crc (uint8_t | None, optional): Invalid header CRC. Defaults to None.
            crc (uint8_t | None, optional): Invalid frame CRC. Defaults to None.
            throw_sts (bool, optional): 
              If True, throws a STSException when an error status is present in the response.
              Defaults to True.

        Returns:
            Frame: Response frame. Can contain an error status if throw_sts == False.

        Raises:
            TimeoutError, BadSeqIdException, BadResponseSizeException, (STSException)
        """

        with self.__transaction_lock:
            if seq_id is None:
                seq_id = self.__seq_id_auto_inc
                self.__seq_id_auto_inc = (self.__seq_id_auto_inc + 1) % 0x100

            self.prepare_frame(
                dif, sif, seq_id, fct_id, svc_id, svc_data, sts_code, payload_len, header_crc, crc
            )
            self.send_out_buffer()
            frame = self.get_frame()

            if frame.seq_id != seq_id:
                raise BadSeqIdException(seq_id, frame.seq_id)
            if throw_sts and frame.sts_code != int(STSCode.success):
                raise STSException(STSCode(frame.sts_code))

            return frame

    def prepare_frame(
        self, dif: Endpoint, sif: Endpoint, seq_id: int, fct_id: int, svc_id: int, svc_data: bytes,
        sts_code: int = 0, payload_len: int | None = None, header_crc: int | None = None, crc: int | None = None
    ) -> None:
        """Build and append a frame to the Framer out buffer.

        Args:
            dif (uint4_t): Destination Interface ID.
            sif (uint4_t): Source interface ID.
            seq_id (uint8_t): Arbitrary number.
            fct_id (uint4_t): Function identifier.
            svc_id (uint4_t): Service identifier.
            svc_data (bytes): Required data for the requested service and function.
            sts_code (uint8_t, optional): Invalid return status code. Defaults to 0.
            payload_len (uint8_t | None, optional): Invalid payload length. Defaults to None.
            header_crc (uint8_t | None, optional): Invalid header CRC. Defaults to None.
            crc (uint8_t | None, optional): Invalid frame CRC. Defaults to None.

        Warning:
            This function is NOT thread safe! 
            It SHALL NOT be called while HK polling.
        """
        frame = Frame(dif, sif, seq_id, fct_id, svc_id, svc_data,
                      sts_code, payload_len, header_crc, crc)
        logger.debug(f"New frame in out_buffer: {frame}")
        self.prepare_raw_frame(frame.get_raw())
        pass

    def prepare_raw_frame(self, raw_frame: bytes) -> None:
        """Append a bytestream to the Framer out buffer.

        Args:
            raw_frame (bytes)

        Warning:
            This function is NOT thread safe! 
            It SHALL NOT be called while HK polling.
        """
        self.__out_buffer += raw_frame

    def send_out_buffer(self) -> None:
        """Send current out buffer through the serial device.

        Warning:
            This function is NOT thread safe! 
            It SHALL NOT be called while HK polling.
        """
        logger.debug(f"Sending out_buffer through serial device...")
        #logger_buffer = self.__out_buffer[0:8]
        #logger.info(f"out_start_buffer: {pretty_hex_list(logger_buffer)}")
        #logger.info(f"out_buffer: {pretty_hex_list(self.__out_buffer)}")
        self.serial_dev.write(bytearray(self.__out_buffer))
        self.__out_buffer = bytearray()

    def get_frame(self) -> Frame:
        """Parse a frame from the in buffer.

        Returns:
            Frame: First valid frame received from serial dev.

        Raises:
            TimeoutError

        Warning:
            This function is NOT thread safe! 
            It SHALL NOT be called while HK polling.
        """
        frame_found = False
        # boggus frame for type checking
        frame: Frame = Frame(
            Endpoint.platform, Endpoint.platform, 0, 0, 0, b'', 0, None, None, None
        )
        while not frame_found:
            self.__in_buffer.search_sof({_SOF})
            try:
                route, payload_len = self.__get_header()
                payload, received_crc = self.__get_payload(payload_len)
                frame = Frame(*route, *payload, None, None, None)
                if frame.crc != received_crc and frame.crc is not None:
                    raise BadCRC(frame.crc, received_crc)
                frame_found = True
            except BadPayloadLen as e:
                logger.warning(f'Bad payload length: {e.received}')
            except BadCRC as e:
                logger.warning(
                    f'Bad CRC: expected: {pretty_hex_list([e.expected])}, received: {pretty_hex_list([e.received])}'
                )

            if not frame_found:
                self.__in_buffer.reset_search()
        logger.debug(f"Parsed a frame from in_buffer: {frame}")
        return frame

    def __get_header(self) -> tuple[tuple[Endpoint, Endpoint], int]:
        route = self.__in_buffer.get_byte()
        sif = route >> 4
        dif = route & 0x0f

        payload_len = self.__in_buffer.get_byte()
        header_crc = self.__in_buffer.get_byte()
        computed_crc = _SOF ^ route ^ payload_len
        if header_crc != computed_crc:
            raise BadCRC(computed_crc, header_crc)

        if payload_len + 1 < _SVC_DATA_OFFSET:
            raise BadPayloadLen(payload_len)

        return (Endpoint(dif), Endpoint(sif)), payload_len

    def __get_payload(self, payload_len) -> tuple[tuple[int, int, int, bytes, int], int]:
        seq_id = self.__in_buffer.get_byte()
        svc_code = self.__in_buffer.get_byte()
        svc_id = svc_code >> 4
        fct_id = svc_code & 0x0f
        sts_code = self.__in_buffer.get_byte()
        svc_data = bytes([
            self.__in_buffer.get_byte() for _ in range(payload_len - _SVC_DATA_OFFSET + 1)
        ])
        received_crc = self.__in_buffer.get_byte()

        return (seq_id, fct_id, svc_id, svc_data, sts_code), received_crc
