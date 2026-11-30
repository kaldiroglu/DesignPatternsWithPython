"""A firewall: a protection proxy in front of a network gateway, with no people in it.

| GoF role    | Class                         |
|-------------|-------------------------------|
| Subject     | `Network`, a protocol         |
| RealSubject | `Gateway`                     |
| Proxy       | `ProxyServer`                 |
| Client      | `three_requests`, through `NetworkServer` |

`ProxyServer` has the methods of `Network` and holds a `Network`. Every request is logged,
then checked, then forwarded, and a refused one never reaches the `Gateway`. The gateway
holds no access rule: called directly, it does what the proxy would have refused.

The gateway, the log and the server are one object each, made when this module is first
imported, so every client shares them.
"""

from functools import partial
from typing import Protocol, runtime_checkable


class ForbiddenAccessError(Exception):
    """Raised by the proxy when a request is not permitted."""


@runtime_checkable
class Network(Protocol):
    """The Subject: what any network endpoint offers. Each method raises
    `ForbiddenAccessError` when the request is not permitted."""

    def telnet(self, ip: str, target_ip: str) -> None: ...

    def ftp(self, ip: str, target_ip: str) -> None: ...


class Gateway:
    """The RealSubject: the gateway that moves the traffic. It does not know it is
    protected, and no access rule appears in it. It counts its calls, so "never reached the
    gateway" is a number."""

    def __init__(self) -> None:
        self.ftp_calls = 0
        self.telnet_calls = 0

    def ftp(self, ip: str, target_ip: str) -> None:
        self.ftp_calls += 1
        print(f"{ip} makes an ftp to {target_ip}")

    def telnet(self, ip: str, target_ip: str) -> None:
        self.telnet_calls += 1
        print(f"{ip} makes a telnet to {target_ip}")

    def reset_counts(self) -> None:
        self.ftp_calls = 0
        self.telnet_calls = 0


class Logger:
    """Records what the proxy was asked to do. The entries are kept as well as printed, so
    a test can show that a refused request was still logged."""

    def __init__(self) -> None:
        self._entries: list[str] = []

    def log(self, message: str) -> None:
        self._entries.append(message)
        print(f"[log] {message}")

    @property
    def entries(self) -> tuple[str, ...]:
        return tuple(self._entries)

    def clear(self) -> None:
        self._entries.clear()


gateway = Gateway()
"""The one gateway of the network."""

logger = Logger()
"""The one log of the network."""


class ProxyServer:
    """The Proxy, a protection proxy: a firewall.

    It logs every request, then checks it, and only then forwards it. A refused request
    raises `ForbiddenAccessError` and never reaches the gateway. This is the role
    `pm3.ProxyPM` plays, in a domain with no people in it.
    """

    def __init__(self, network: Network = gateway, log: Logger = logger) -> None:
        self._gateway = network
        self._log = log

    def ftp(self, ip: str, target_ip: str) -> None:
        self._log.log(f"{ip} wants to ftp to {target_ip}")
        self._filter("ftp", ip, target_ip)
        self._gateway.ftp(ip, target_ip)

    def telnet(self, ip: str, target_ip: str) -> None:
        self._log.log(f"{ip} wants to telnet to {target_ip}")
        self._filter("telnet", ip, target_ip)
        self._gateway.telnet(ip, target_ip)

    def _filter(self, protocol: str, ip: str, target_ip: str) -> None:
        """The access rules. The gateway knows nothing about them."""
        match protocol:
            case "ftp" if target_ip.startswith("192"):
                raise ForbiddenAccessError(f"ftp to {target_ip} is not permitted")
            case "telnet" if ip.startswith("10."):
                raise ForbiddenAccessError(f"telnet from {ip} is not permitted")


class NetworkServer:
    """How a client gets a `Network`: the server hands out a `ProxyServer`. The type it
    returns is `Network`, so no client can tell, and none is given the `Gateway`."""

    def __init__(self) -> None:
        self._network: Network = ProxyServer()

    @property
    def network(self) -> Network:
        return self._network


server = NetworkServer()
"""The one server that hands out the network."""


def three_requests() -> None:
    """Three requests: one refused by the telnet rule, one by the ftp rule, one allowed."""
    network = server.network
    my_ip = "10.0.0.2"

    # The log and the counts are shared by the whole program, so a run starts them at zero.
    logger.clear()
    gateway.reset_counts()

    requests = (
        partial(network.telnet, my_ip, "88.168.2.200"),  # refused: from 10.*
        partial(network.ftp, my_ip, "192.168.2.200"),  # refused: to 192.*
        partial(network.ftp, my_ip, "202.168.2.200"),  # allowed
    )
    for send in requests:
        try:
            send()
        except ForbiddenAccessError as refusal:
            print(f"refused: {refusal}")

    print()
    print(f"requests logged by the proxy : {len(logger.entries)}")
    print(f"requests that reached the gateway : {gateway.ftp_calls + gateway.telnet_calls}")
    print("""
Three requests logged, one forwarded. The two refused ones never
reached the gateway — and the gateway contains no rule that could
have refused them.

Same shape as pm3.ProxyPM, in a domain with no people in it.""")
