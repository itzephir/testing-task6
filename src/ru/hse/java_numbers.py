"""Числовые тела ответов сервера в формате Java ObjectOutputStream."""

from base64 import b64decode, b64encode
from struct import Struct

# Заголовки из OperationResponse.toResultString() в HomeTask04Java.jar.
# После заголовка идёт только поле value (big-endian). Принимаем три
# известных формата чисел, не десериализуя произвольные объекты из сети.
_LONG = b64decode(
    "rO0ABXNyAA5qYXZhLmxhbmcuTG9uZzuL5JDMjyPfAgABSgAFdmFsdWV4cgAQ"
    "amF2YS5sYW5nLk51bWJlcoaslR0LlOCLAgAAeHA="
)
_INTEGER = b64decode(
    "rO0ABXNyABFqYXZhLmxhbmcuSW50ZWdlchLioKT3gYc4AgABSQAFdmFsdWV4"
    "cgAQamF2YS5sYW5nLk51bWJlcoaslR0LlOCLAgAAeHA="
)
_DOUBLE = b64decode(
    "rO0ABXNyABBqYXZhLmxhbmcuRG91YmxlgLPCSilr+wQCAAFEAAV2YWx1ZXhy"
    "ABBqYXZhLmxhbmcuTnVtYmVyhqyVHQuU4IsCAAB4cA=="
)
_FORMATS = {_LONG: Struct(">q"), _INTEGER: Struct(">i"), _DOUBLE: Struct(">d")}


def encode_number(value: object) -> str:
    if isinstance(value, float):
        header = _DOUBLE
    elif isinstance(value, int) and not isinstance(value, bool):
        header = _LONG
    else:
        raise TypeError("Expected a session number or a balance")
    return b64encode(header + _FORMATS[header].pack(value)).decode("ascii")


def decode_number(payload: str) -> int | float:
    data = b64decode(payload, validate=True)
    for header, field in _FORMATS.items():
        if len(data) == len(header) + field.size and data.startswith(header):
            return field.unpack_from(data, len(header))[0]
    raise ValueError("Unsupported Java number")
