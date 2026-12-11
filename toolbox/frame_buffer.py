import logging

from serial import Serial

logger = logging.getLogger(__name__)


class FrameBuffer:
    def __init__(self, serial_dev: Serial, max_size: int):
        self.__serial_dev: Serial = serial_dev
        self.__current = 0
        self.__size = 0
        self.__max_size = max_size
        self.__buf: list[int] = []

    def reset_search(self):
        self.__current = 1

    def __move_sof_to_start(self):
        self.__size = len(self.__buf[self.__current - 1:])
        self.__buf = self.__buf[self.__current - 1:]
        self.__current = 1

    def search_sof(self, possible_sofs: set[int]):
        read_byte = self.get_byte(False)
        while read_byte not in possible_sofs:
            logger.warning(f"Read garbage byte {read_byte}")
            read_byte = self.get_byte(False)

        if self.__current > 1:
            self.__move_sof_to_start()
        return read_byte

    def get_byte(self, append=True) -> int:
        if self.__current >= self.__size:
            if append:
                self.__size += self.__read(self.__current,
                                           self.__max_size - self.__current)
            else:
                self.__size = self.__read(0, self.__max_size)
                self.__current = 0
        ret = self.__buf[self.__current]
        self.__current += 1
        return ret

    def __read(self, offset, size):
        read_bytes = list(self.__serial_dev.read())
        if len(read_bytes) == 0:
            raise TimeoutError(f'"{self.__serial_dev.port}"')
        self.__buf[offset:] = read_bytes
        return len(read_bytes)
