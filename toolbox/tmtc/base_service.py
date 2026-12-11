from toolbox.framer import Endpoint, Framer, SVCCode, Frame, BadResponseSizeException


class BaseService:
    """Base service class"""

    _framer: Framer
    _dif = Endpoint.camera

    def __init__(self, framer: Framer,) -> None:
        self._framer = framer

    def _base_tc_transaction(self, svc_code: tuple[int, int], svc_data: bytes,
                             response_size: int | None = None) -> Frame:
        frame = self._framer.base_tc_transaction(
            self._dif, Endpoint.platform, None, *svc_code, svc_data)
        if response_size is not None and response_size != len(frame.svc_data):
            raise BadResponseSizeException(response_size, len(frame.svc_data))
        return frame
