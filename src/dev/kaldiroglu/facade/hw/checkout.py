"""Homework 1: a checkout over four subsystems, and what the facade must undo when a step
fails.

| GoF role          | Class                                                           |
|-------------------|-----------------------------------------------------------------|
| Facade            | `CheckoutFacade`                                                |
| subsystem classes | `InventoryService`, `PaymentService`, `ShippingService`, `ReceiptService` |

One call reserves the stock, takes the payment, books the shipment and sends a receipt.
That is the easy half. The exercise is partial failure: the stock is reserved, then the
payment is declined. Someone must put the stock back. If the facade does not, every caller
must know how to undo a reservation, which is the subsystem knowledge the facade is there
to remove. So the facade undoes the earlier steps, in reverse order. This is a cost of the
pattern: a facade over several subsystems is responsible for work left half done.
"""

from dataclasses import dataclass
from decimal import Decimal
from typing import Self

PAYMENT_LIMIT = Decimal("1000")
"""The largest payment the payment service accepts."""


class PaymentDeclinedError(RuntimeError):
    """The payment service refused a charge."""


class InventoryService:
    """Subsystem class: the stock on hand, and how many reservations are held."""

    def __init__(self) -> None:
        self._stock = {"SKU-100": 5, "SKU-200": 0}
        self._reservations = 0

    def reserve(self, sku: str, quantity: int) -> bool:
        """Takes `quantity` out of stock, or returns `False` when there is not enough."""
        on_hand = self._stock.get(sku, 0)
        if on_hand < quantity:
            return False
        self._stock[sku] = on_hand - quantity
        self._reservations += 1
        return True

    def release(self, sku: str, quantity: int) -> None:
        """Puts a reserved quantity back into stock."""
        self._stock[sku] = self._stock.get(sku, 0) + quantity
        self._reservations -= 1

    @property
    def reservations(self) -> int:
        return self._reservations


class PaymentService:
    """Subsystem class: charges a customer, and refunds a charge."""

    def __init__(self) -> None:
        self._charges = 0
        self._refunds = 0

    def charge(self, customer_id: str, amount: Decimal) -> str:
        """Charges `amount` and returns the payment reference. Raises
        `PaymentDeclinedError` above the limit."""
        if amount > PAYMENT_LIMIT:
            raise PaymentDeclinedError("payment declined: over the limit")
        self._charges += 1
        return f"PAY-{self._charges}"

    def refund(self, reference: str) -> None:
        self._refunds += 1

    @property
    def charges(self) -> int:
        return self._charges

    @property
    def refunds(self) -> int:
        return self._refunds


class ShippingService:
    """Subsystem class: books a shipment to an address."""

    def __init__(self) -> None:
        self._bookings = 0

    def book(self, sku: str, quantity: int, address: str) -> str:
        """Books the shipment and returns its reference. Raises `ValueError` for an empty
        address."""
        if not address.strip():
            raise ValueError("no delivery address")
        self._bookings += 1
        return f"SHIP-{self._bookings}"

    @property
    def bookings(self) -> int:
        return self._bookings


class ReceiptService:
    """Subsystem class: emails a receipt."""

    def __init__(self) -> None:
        self._sent: list[str] = []

    def email(self, customer_id: str, payment_reference: str,
              shipment_reference: str) -> None:
        self._sent.append(f"{customer_id}/{payment_reference}/{shipment_reference}")

    @property
    def sent(self) -> tuple[str, ...]:
        return tuple(self._sent)


@dataclass(frozen=True)
class OrderResult:
    """What the facade gives back: one value, not four. A client that must put the outcome
    together from four subsystem answers has not been made simpler."""

    placed: bool
    payment_reference: str | None = None
    shipment_reference: str | None = None
    failure: str | None = None

    @classmethod
    def success(cls, payment: str, shipment: str) -> Self:
        return cls(True, payment, shipment)

    @classmethod
    def failed(cls, reason: str) -> Self:
        return cls(False, failure=reason)


class CheckoutFacade:
    """The Facade: one call for four, and the one place that undoes a half-done order."""

    def __init__(self, inventory: InventoryService, payments: PaymentService,
                 shipping: ShippingService, receipts: ReceiptService) -> None:
        self._inventory = inventory
        self._payments = payments
        self._shipping = shipping
        self._receipts = receipts

    def place_order(self, customer_id: str, sku: str, quantity: int, amount: Decimal,
                    address: str) -> OrderResult:
        """Reserves, charges, books and sends the receipt. When a step fails, it undoes
        the steps before it, the latest first, and says why the order failed."""
        if not self._inventory.reserve(sku, quantity):
            return OrderResult.failed(f"out of stock: {sku}")

        try:
            payment = self._payments.charge(customer_id, amount)
        except Exception as error:
            self._inventory.release(sku, quantity)
            return OrderResult.failed(str(error))

        try:
            shipment = self._shipping.book(sku, quantity, address)
        except Exception as error:
            self._payments.refund(payment)
            self._inventory.release(sku, quantity)
            return OrderResult.failed(str(error))

        self._receipts.email(customer_id, payment, shipment)
        return OrderResult.success(payment, shipment)


def three_orders() -> None:
    """Three orders: one placed, one out of stock, and one with a declined payment."""
    inventory = InventoryService()
    payments = PaymentService()
    receipts = ReceiptService()
    checkout = CheckoutFacade(inventory, payments, ShippingService(), receipts)

    print(checkout.place_order("c-1", "SKU-100", 1, Decimal("49.90"), "Kadikoy, Istanbul"))
    print(checkout.place_order("c-2", "SKU-200", 1, Decimal("10.00"), "Kadikoy, Istanbul"))
    print(checkout.place_order("c-3", "SKU-100", 1, Decimal("5000.00"), "Kadikoy, Istanbul"))

    print(f"\nreservations still held : {inventory.reservations}")
    print(f"charges / refunds       : {payments.charges} / {payments.refunds}")
    print(f"receipts sent           : {len(receipts.sent)}")
    print("""
One reservation, for the order that succeeded. The declined payment
did not leave stock held — the facade put it back.

That is the part of this exercise worth arguing about: a facade over
several subsystems inherits responsibility for partial failure, and
the alternative is every caller knowing how to undo a reservation.""")
