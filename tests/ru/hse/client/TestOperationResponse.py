from base64 import b64decode

import javaobj
import pytest

from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse


@pytest.mark.parametrize(
    ("value", "java_type"),
    [(0, "java.lang.Long"), (2**40, "java.lang.Long"), (125.5, "java.lang.Double")],
)
def test_numeric_response(value, java_type):
    message = OperationResponse(OperationResponse.SUCCEED, value).to_result_string()

    code, mode, payload = message.split("|")
    assert (code, mode) == ("0", "2")
    number = javaobj.loads(b64decode(payload))
    assert number.get_class().name == java_type
    assert number.value == value
    assert OperationResponse.from_string(message).body == value


def test_nested_response_preserves_text_with_separator():
    response = OperationResponse.from_string("4|3|5|1|left|right")
    error = OperationException(response)

    assert response.code == OperationResponse.INCORRECT_RESPONSE
    assert response.body.code == OperationResponse.UNDEFINED_ERROR
    assert response.body.body == "left|right"
    assert error.to_result_string() == "4|3|5|1|left|right"
    assert "left|right" in str(error)


@pytest.mark.parametrize(
    "message", ["bad", "-1", "0|1", "0|2|%%%", "0|2|YQ==", "0|9|x"]
)
def test_malformed_response(message):
    response = OperationResponse.from_string(message)
    assert response.code == OperationResponse.UNDEFINED_ERROR
    assert response.body == message
