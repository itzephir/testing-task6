from __future__ import annotations

from ru.hse.java_numbers import decode_number, encode_number


class OperationResponse:
    # Константы кодов
    SUCCEED = 0
    ALREADY_LOGGED = 1
    NOT_LOGGED = 2
    NO_USER_INCORRECT_PASSWORD = 3
    INCORRECT_RESPONSE = 4
    UNDEFINED_ERROR = 5
    INCORRECT_SESSION = 6
    NO_MONEY = 7
    ENCODING_ERROR = 8
    ALREADY_INITIATED = 9
    NULL_ARGUMENT = 10
    CONNECTION_ERROR = 11

    CONNECTION_ERROR_RESPONSE: OperationResponse
    NOT_LOGGED_RESPONSE: OperationResponse
    INCORRECT_SESSION_RESPONSE: OperationResponse

    def __init__(self, code: int, body: object = None):
        self.code = code
        self.body = body

    def to_result_string(self) -> str:
        if self.body is None:
            return str(self.code)
        if isinstance(self.body, OperationResponse):
            return f"{self.code}|3|{self.body.to_result_string()}"
        if isinstance(self.body, str):
            return f"{self.code}|1|{self.body}"
        return f"{self.code}|2|{encode_number(self.body)}"

    @classmethod
    def from_string(cls, string: str) -> OperationResponse:
        try:
            code_text, separator, tail = string.partition("|")
            code = int(code_text)
            if code < 0:
                return cls(cls.UNDEFINED_ERROR, string)
            if not separator:
                return cls(code)
            mode, payload = tail.split("|", 1)
            return cls(code, cls._parse_body(mode, payload))
        except ValueError:
            return cls(cls.UNDEFINED_ERROR, string)

    @classmethod
    def _parse_body(
        cls, mode: str, payload: str
    ) -> str | int | float | OperationResponse:
        if mode == "1":
            return payload
        if mode == "2":
            return decode_number(payload)
        if mode == "3":
            return cls.from_string(payload)
        raise ValueError("Unknown response mode")

    @classmethod
    def code_to_error_message(cls, code: int) -> str:
        messages = {
            cls.SUCCEED: "SUCCEED",
            cls.ALREADY_LOGGED: "ALREADY LOGGED OR REGISTERED",
            cls.NOT_LOGGED: "NOT LOGGED",
            cls.NO_USER_INCORRECT_PASSWORD: "INCORRECT PASSWORD OR NO SUCH USER",
            cls.INCORRECT_RESPONSE: "INCORRECT RESPONCE",
            cls.UNDEFINED_ERROR: "UNDEFINED ERROR",
            cls.INCORRECT_SESSION: "INCORRECT SESSION NUMBER",
            cls.NO_MONEY: "NOT ENOUGH MONEYS ON BALANCE",
            cls.ENCODING_ERROR: "ENCODING CANNOT BE MADE",
            cls.ALREADY_INITIATED: "ACCOUNT WAS ALREADY INITIATED",
            cls.NULL_ARGUMENT: "Null argument is prohibited",
            cls.CONNECTION_ERROR: "No connection to server",
        }
        return messages.get(code, f"CODE_{code}")

    def __str__(self) -> str:
        message = self.code_to_error_message(self.code)
        return message if self.body is None else f"{message}[{self.body}]"


OperationResponse.CONNECTION_ERROR_RESPONSE = OperationResponse(
    OperationResponse.CONNECTION_ERROR
)
OperationResponse.NOT_LOGGED_RESPONSE = OperationResponse(OperationResponse.NOT_LOGGED)
OperationResponse.INCORRECT_SESSION_RESPONSE = OperationResponse(
    OperationResponse.INCORRECT_SESSION
)
