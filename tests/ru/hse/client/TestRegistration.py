from secrets import token_hex
from unittest.mock import create_autospec

import pytest

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse
from ru.hse.client.AccountManager import AccountManager


def test_registration_with_session_zero():
    auth = create_autospec(IAuthorizationSource)
    auth.register.return_value = OperationResponse(OperationResponse.SUCCEED, 0)
    auth.logout.return_value = OperationResponse(OperationResponse.SUCCEED)
    manager = AccountManager(auth, create_autospec(IAccountDataSource))

    account = manager.register("user", token_hex(12))

    assert account is not None
    assert account.active_session == 0
    assert manager.logout(account)
    auth.logout.assert_called_once_with("user", 0)


@pytest.mark.parametrize("invalid_session", [None, False, "1"])
def test_registration_rejects_invalid_session(invalid_session):
    auth = create_autospec(IAuthorizationSource)
    auth.register.return_value = OperationResponse(
        OperationResponse.SUCCEED, invalid_session
    )
    manager = AccountManager(auth, create_autospec(IAccountDataSource))

    assert manager.register("user", token_hex(12)) is None
    assert (
        manager.get_exceptions()[0].response.code
        == OperationResponse.INCORRECT_RESPONSE
    )
    auth.logout.assert_not_called()
