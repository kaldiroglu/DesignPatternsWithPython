"""The firewall: a protection proxy earns its place by what it stops, so the tests count
what reached the gateway, not what was printed.
"""

import ast
from collections.abc import Iterator
from typing import get_type_hints

import pytest
from printed import SRC, by

from dev.kaldiroglu.proxy.network import firewall
from dev.kaldiroglu.proxy.network.firewall import (
    ForbiddenAccessError,
    Gateway,
    Network,
    NetworkServer,
    ProxyServer,
)

MY_IP = "10.0.0.2"


@pytest.fixture
def gateway() -> Iterator[Gateway]:
    """The shared gateway and log, each started at zero, as the run does."""
    firewall.gateway.reset_counts()
    firewall.logger.clear()
    yield firewall.gateway
    firewall.gateway.reset_counts()
    firewall.logger.clear()


@pytest.fixture
def network(gateway: Gateway) -> ProxyServer:
    return ProxyServer(gateway)


def test_a_permitted_request_reaches_the_gateway_once(
        gateway: Gateway, network: ProxyServer) -> None:
    """a permitted request reaches the gateway, once"""
    printed = by(lambda: network.ftp(MY_IP, "202.168.2.200"))

    assert gateway.ftp_calls == 1
    assert printed == [f"[log] {MY_IP} wants to ftp to 202.168.2.200",
                       f"{MY_IP} makes an ftp to 202.168.2.200"]


def test_ftp_to_a_192_address_is_refused_and_never_reaches_the_gateway(
        gateway: Gateway, network: ProxyServer) -> None:
    """ftp to a 192 address is refused, and never reaches the gateway"""
    with pytest.raises(ForbiddenAccessError, match="not permitted"):
        network.ftp(MY_IP, "192.168.2.200")

    assert gateway.ftp_calls == 0


def test_telnet_from_a_10_address_is_refused_and_never_reaches_the_gateway(
        gateway: Gateway, network: ProxyServer) -> None:
    """telnet from a 10 address is refused, and never reaches the gateway"""
    with pytest.raises(ForbiddenAccessError):
        network.telnet(MY_IP, "88.168.2.200")

    assert gateway.telnet_calls == 0


def test_a_refused_request_is_still_logged(network: ProxyServer) -> None:
    """a refused request is still logged: the proxy saw it"""
    with pytest.raises(ForbiddenAccessError):
        network.ftp(MY_IP, "192.168.2.200")

    assert len(firewall.logger.entries) == 1
    assert "wants to ftp" in firewall.logger.entries[0]


def test_the_gateway_holds_no_access_rule(gateway: Gateway) -> None:
    """straight at the gateway, the forbidden request succeeds: the rule lives in the
    proxy and only there"""
    gateway.ftp(MY_IP, "192.168.2.200")

    assert gateway.ftp_calls == 1


def test_clients_are_handed_the_proxy_never_the_gateway() -> None:
    """the server hands out a ProxyServer, typed as a Network, and the proxy and the
    gateway both satisfy Network"""
    handed = firewall.server.network

    assert type(handed) is ProxyServer
    assert get_type_hints(NetworkServer.network.fget)["return"] is Network
    assert isinstance(ProxyServer(), Network)
    assert isinstance(Gateway(), Network)


def test_every_name_in_the_example_is_english() -> None:
    """every class, function and attribute the example defines has an ASCII name, and the
    refusal is a ForbiddenAccessError"""
    tree = ast.parse((SRC / "dev/kaldiroglu/proxy/network/firewall.py").read_text("utf-8"))
    names = {node.name for node in ast.walk(tree)
             if isinstance(node, (ast.ClassDef, ast.FunctionDef))}
    names |= {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    names |= {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}

    assert "ForbiddenAccessError" in names
    assert all(name.isascii() for name in names)
    assert issubclass(ForbiddenAccessError, Exception)


def test_the_telnet_rule_is_about_the_10_network_only(
        gateway: Gateway, network: ProxyServer) -> None:
    """the telnet rule is about the 10 network: 100.* and 101.* are not in it"""
    network.telnet("100.64.0.1", "88.168.2.200")
    network.telnet("101.2.3.4", "88.168.2.200")

    assert gateway.telnet_calls == 2


def test_the_run() -> None:
    """what the run prints: three requests logged, one forwarded"""
    assert by(firewall.three_requests) == [
        f"[log] {MY_IP} wants to telnet to 88.168.2.200",
        f"refused: telnet from {MY_IP} is not permitted",
        f"[log] {MY_IP} wants to ftp to 192.168.2.200",
        "refused: ftp to 192.168.2.200 is not permitted",
        f"[log] {MY_IP} wants to ftp to 202.168.2.200",
        f"{MY_IP} makes an ftp to 202.168.2.200",
        "",
        "requests logged by the proxy : 3",
        "requests that reached the gateway : 1",
        "",
        "Three requests logged, one forwarded. The two refused ones never",
        "reached the gateway — and the gateway contains no rule that could",
        "have refused them.",
        "",
        "Same shape as pm3.ProxyPM, in a domain with no people in it.",
    ]
