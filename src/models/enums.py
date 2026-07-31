from enum import Enum

"""
    Design Notes:

    Enums replace string literals with a closed set of valid values.

    This prevents invalid states, reduces typographical errors, improves type checking, and centralizes valid options in one place.
"""


class OrderSide(Enum):
    """
        Responsibility: Represent the intention of the order.
        Role: Provide a type-safe representation of an order's direction.
        Owns: The valid states of an order's side.
        Collaborates with: Order class.
        Does not do: 
            - Update the order side.
            - Create orders.
    """

    BUY = "BUY"
    SELL = "SELL"


class OrderStatus(Enum):
    """
        Responsibility: Represent the status of the order.
        Role: Provide a type-safe representation of an order's status.
        Owns: The order's lifecycle and valid status.
        Collaborates with: Order class.
        Does not do: 
            - Update the order status.
            - Create orders.
    """
    
    OPEN = "OPEN"
    CANCELLED = "CANCELLED"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    FILLED = "FILLED"


class OrderType(Enum):
    """
        Responsibility: Represent the type of the order.
        Role: Provide a type-safe representation of an order's type.
        Owns: Wether the order will be treated as a limit order or market order.
        Collaborates with: Order class.
        Does not do: 
            - Update the order type.
            - Create orders.
            - Run a matching algorithm.
    """

    LIMIT_ORDER = "LIMIT_ORDER"
    MARKET_ORDER = "MARKET_ORDER"
