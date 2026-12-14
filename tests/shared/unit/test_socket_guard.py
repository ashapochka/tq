"""Tests of the autouse fixture that refuses a connection leaving this machine (ADR-47 N-2)."""

import socket

import pytest


@pytest.mark.parametrize("host", ["203.0.113.7", "8.8.8.8", "93.184.216.34"])
def test_a_connection_to_a_non_loopback_address_is_refused_before_it_is_made(host: str) -> None:
    with (
        socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client,
        pytest.raises(AssertionError, match="may not connect outside this machine"),
    ):
        client.connect((host, 9))


def test_a_connection_to_loopback_is_still_allowed() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind(("127.0.0.1", 0))
        server.listen(1)
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
            client.settimeout(5)
            client.connect(server.getsockname())
            peer, _ = server.accept()
            peer.close()
