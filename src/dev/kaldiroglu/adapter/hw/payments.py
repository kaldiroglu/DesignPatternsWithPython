"""Homework 1: a payment gateway from 2004 behind the payment protocol of the application.

Three differences must be handled, and only the first is renaming:

1. Names: `submit_txn` becomes `charge`.
2. Data: a `Decimal` amount in lira becomes a whole number of cents, and the rounding rule
   is a decision that must be made and written down once.
3. Errors: status codes become an exception.

The third carries the risk. A code the adapter has never seen must still be a failure:
if the adapter translates only the codes it knows, a declined payment becomes a delivered
order.

The gateway returns its result in a list that the caller passes in, an idiom from a
language without several return values. The adapter is where that idiom stops.
"""

from decimal import ROUND_HALF_UP, Decimal
from typing import Protocol, runtime_checkable

CENT = Decimal("0.01")


class LegacyGateway:
    """The Adaptee: a gateway from 2004 that cannot change.

    Amounts are whole cents. A failure is a status code, not an exception. The method names
    describe the protocol on the wire, not what the caller wants.
    """

    OK = 0
    INSUFFICIENT_FUNDS = 51
    CARD_EXPIRED = 54
    UNKNOWN_CUSTOMER = 14

    def __init__(self) -> None:
        self._next_reference = 1000
        self._call_count = 0

    def submit_txn(self, cust_id: str, amount_in_cents: int, out: list[str]) -> None:
        """Submits a transaction. `out` has two items: `out[0]` gets the status code and
        `out[1]` the reference."""
        self._call_count += 1
        if not cust_id.strip():
            out[0] = str(self.UNKNOWN_CUSTOMER)
            return
        if amount_in_cents > 100_000:
            out[0] = str(self.INSUFFICIENT_FUNDS)
            return
        out[0] = str(self.OK)
        out[1] = f"TXN-{self._next_reference}"
        self._next_reference += 1

    def reverse_txn(self, reference: str, amount_in_cents: int) -> int:
        """Reverses a transaction, and returns a status code."""
        self._call_count += 1
        return self.OK if reference.startswith("TXN-") else self.UNKNOWN_CUSTOMER

    @property
    def call_count(self) -> int:
        """How many times the gateway was called."""
        return self._call_count


class PaymentDeclinedError(RuntimeError):
    """How the application says that a payment did not happen."""

    def __init__(self, message: str, provider_code: int) -> None:
        super().__init__(message)
        self.provider_code = provider_code


@runtime_checkable
class PaymentProcessor(Protocol):
    """The Target: what the application expects of anything that takes money. It takes
    `Decimal` amounts, and it reports a failure by raising `PaymentDeclinedError`."""

    def charge(self, customer_id: str, amount: Decimal) -> str:
        """Takes the payment, and returns the provider's reference for it."""
        ...

    def refund(self, reference: str, amount: Decimal) -> None: ...


class LegacyGatewayAdapter:
    """The Adapter: the old gateway, used as a `PaymentProcessor`."""

    def __init__(self, gateway: LegacyGateway) -> None:
        self._gateway = gateway

    def charge(self, customer_id: str, amount: Decimal) -> str:
        out = ["", ""]
        self._gateway.submit_txn(customer_id, to_cents(amount), out)
        code = int(out[0])
        if code != LegacyGateway.OK:
            raise PaymentDeclinedError(describe(code), code)
        return out[1]

    def refund(self, reference: str, amount: Decimal) -> None:
        code = self._gateway.reverse_txn(reference, to_cents(amount))
        if code != LegacyGateway.OK:
            raise PaymentDeclinedError(describe(code), code)


def to_cents(amount: Decimal) -> int:
    """The amount in whole cents, rounded half up: a decision made once, in one place."""
    return int(amount.quantize(CENT, rounding=ROUND_HALF_UP) * 100)


def describe(code: int) -> str:
    """The message for a status code the gateway returns.

    The last case matters most: a code the adapter does not know is still a failure.
    """
    match code:
        case LegacyGateway.INSUFFICIENT_FUNDS:
            return "insufficient funds"
        case LegacyGateway.CARD_EXPIRED:
            return "card expired"
        case LegacyGateway.UNKNOWN_CUSTOMER:
            return "unknown customer"
        case _:
            return f"declined by the gateway, code {code}"


def three_charges() -> None:
    """One charge that succeeds, and two that the gateway declines."""
    payments: PaymentProcessor = LegacyGatewayAdapter(LegacyGateway())

    print(f"charged, reference: {payments.charge('cust-1', Decimal('249.99'))}")

    for customer_id, amount in (("cust-1", Decimal("5000.00")), ("", Decimal("10.00"))):
        try:
            payments.charge(customer_id, amount)
        except PaymentDeclinedError as declined:
            print(f"declined: {declined} (code {declined.provider_code})")

    print("""
The application deals in Decimal and exceptions. The gateway deals
in integer cents, status codes and an out-parameter list.

Only one of those three mismatches was about method names.""")
