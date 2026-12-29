import socket
from scripts.launch import choose_port


def test_port_fallback():
    with socket.socket() as occupied:
        try:
            occupied.bind(("127.0.0.1", 0))
        except PermissionError:
            import pytest
            pytest.skip("Sandbox prohibits loopback socket binding")
        port = occupied.getsockname()[1]
        assert choose_port(port) != port
