from unittest.mock import Mock, patch

import pytest
import requests

from ru.hse.OperationResponse import OperationResponse
from ru.hse.client.ApiClient import ApiClient


def test_deposit_request():
    api = ApiClient("https://example.test/")
    with patch("requests.post") as post:
        post.return_value = Mock(spec=requests.Response, text="0")
        response = api.deposit("user", session=0, balance=15.0)

    post.assert_called_once_with(
        "https://example.test/account/deposit",
        json={"login": "user", "session": 0, "amount": 15.0},
        timeout=5,
    )
    post.return_value.raise_for_status.assert_called_once_with()
    assert response.code == OperationResponse.SUCCEED


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (requests.Timeout, OperationResponse.CONNECTION_ERROR),
        (requests.ConnectionError, OperationResponse.CONNECTION_ERROR),
        (requests.HTTPError, OperationResponse.UNDEFINED_ERROR),
    ],
)
def test_request_error(error, expected):
    api = ApiClient("https://example.test")
    with patch("requests.post", side_effect=error):
        response = api.get_balance("user", 1)
    assert response.code == expected


def test_ping_retries():
    api = ApiClient("https://example.test")
    with patch("ru.hse.client.ApiClient.ping") as ping:
        ping.return_value = Mock(is_alive=True)
        assert api.ping("localhost", retry_count=2)
    ping.assert_called_once_with("localhost", count=3, timeout=1, privileged=False)
