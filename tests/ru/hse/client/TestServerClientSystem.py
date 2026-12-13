import os
import socket
import time
from pathlib import Path
from secrets import token_hex
from shutil import which
from subprocess import PIPE, Popen, TimeoutExpired  # nosec B404

import pytest
import requests

from ru.hse.client.Client import Client


def _wait_server(url: str, process: Popen, timeout_s: float = 12.0) -> None:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        if process.poll() is not None:
            pytest.fail(f"Java server exited with code {process.returncode}")
        try:
            requests.get(url, timeout=0.5).raise_for_status()
            return
        except requests.RequestException:
            time.sleep(0.1)
    pytest.fail(f"Server did not start on {url} within {timeout_s}s")


@pytest.fixture(scope="module")
def server_for_tests(tmp_path_factory):
    server_url = os.getenv("SERVER_URL")
    if server_url:
        yield server_url
        return

    java = which("java")
    if java is None:
        pytest.fail("The system tests require Java 17 or newer")
    jar = Path(__file__).resolve().parents[4] / "server" / "HomeTask04Java.jar"
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    url = f"http://127.0.0.1:{port}"

    # Путь к JAR задан в проекте, порт выдан ОС. Shell не используется.
    with Popen(  # nosec B603
        [java, "-jar", str(jar), str(port)],
        cwd=tmp_path_factory.mktemp("accounts"),
        stdin=PIPE,
        text=True,
    ) as process:
        try:
            _wait_server(url, process)
            yield url
        finally:
            try:
                process.communicate("stop\n", timeout=5)
            except TimeoutExpired:
                process.kill()
                process.wait()


@pytest.fixture
def client(server_for_tests):
    return Client(server_for_tests, None)


class TestServerClientSystem:
    def test_client_register_success(self, client):
        login = f"loginRegisterCorrect_{token_hex(8)}"
        account = client.register(login, token_hex(12))

        assert account is not None
        # В новой базе первая сессия получает номер 0.
        assert type(account.active_session) is int
        assert account.active_session >= 0
        assert client.logout(account)

    def test_client_login_success(self, client):
        login = f"loginCorrectForRelogin_{token_hex(8)}"
        password = token_hex(12)
        account = client.register(login, password)
        assert account is not None
        assert client.logout(account)

        account = client.login(login, password)
        assert account is not None
        assert type(account.active_session) is int
        assert account.active_session >= 0
        assert client.logout(account)

    def test_balance_after_deposit_and_withdrawal(self, client):
        account = client.register(f"balance_{token_hex(8)}", token_hex(12))
        assert account is not None
        try:
            initial = client.get_balance(account)
            assert client.deposit(account, 125.5) == initial + 125.5
            assert client.withdraw(account, 20.25) == initial + 105.25
            assert client.get_balance(account) == initial + 105.25
        finally:
            client.logout(account)
