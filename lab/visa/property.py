import numbers
import typing


def _parse_property(type, value):
    if type == bool:
        return value == "1"
    elif issubclass(type, numbers.Number):
        return type(value)
    elif type == str:
        return value
    elif typing.get_origin(type) == list:
        item_type = typing.get_args(type)[0]
        return [_parse_property(item_type, v) for v in value.split(",")]
    elif typing.get_origin(type) == tuple:
        item_types = typing.get_args(type)
        values = value.split(",")
        return tuple(
            _parse_property(item_type, v) for item_type, v in zip(item_types, values)
        )


def _render_property(value):
    if isinstance(value, bool):
        return "1" if value else "0"
    elif isinstance(value, numbers.Number):
        return str(value)
    elif isinstance(value, str):
        return value
    elif isinstance(value, list) or isinstance(value, tuple):
        return ",".join(_render_property(v) for v in value)


class Property[Hint]:
    def __init__(self, key, type=str):
        self.key = key
        self.type = type

    def __get__(self, instance, _) -> Hint:
        return _parse_property(self.type, instance._query(self.key + "?"))

    def __set__(self, instance, value: Hint):
        instance._write(f"{self.key} {_render_property(value)}")
