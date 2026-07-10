from datetime import datetime, timezone
from uuid import UUID, uuid4
from decimal import Decimal
from src.config.symbols import VALID_SYMBOLS
from src.exceptions.order_exceptions import (InvalidPrice, InvalidQuantity, InvalidSymbol, InvalidType)
from src.models.enums import (OrderSide, OrderStatus, OrderType)


class Order:

    def __init__(self, 
                 side: OrderSide, 
                 original_quantity: int,
                 user_id: UUID, 
                 symbol: str, 
                 price: Decimal | None, 
                 order_type: OrderType, 
                 remaining_quantity: int | None = None, 
                 created_at: datetime | None = None, 
                 order_id: UUID | None = None,
                 order_status: OrderStatus | None = None):

        Order._validate_order(original_quantity, symbol, order_type, price)

        self.side = side


        self.original_quantity = original_quantity

        if remaining_quantity is None:
            self.remaining_quantity = original_quantity
        else:
            self.remaining_quantity = remaining_quantity
        
        self.price = price

        if created_at is None:
            self.timestamp = datetime.now(timezone.utc)
        else:
            self.timestamp = created_at

        if order_id is None:
            self.id = uuid4()
        else:
            self.id = order_id

        if order_status is None:
            self.status = OrderStatus.OPEN
        else:
            self.status = order_status

        self.user_id = user_id
        self.symbol = symbol.upper()
        self.order_type = order_type

    def __repr__(self):
        return (f"""
                side = {self.side}
                original quantity = {self.original_quantity}
                remaining quantity = {self.remaining_quantity}
                price = {self.price}
                created at = {self.timestamp}
                status = {self.status}
                symbol = {self.symbol}
                order type = {self.order_type}
                order id = {self.id}
                """)

    @staticmethod
    def _validate_quantity(quantity: int) -> None:
        if quantity <= 0:
            raise InvalidQuantity

    @staticmethod
    def _validate_symbol(symbol: str) -> None:
        if symbol.upper() not in VALID_SYMBOLS:
            raise InvalidSymbol

    @staticmethod
    def _validate_order(quantity: int, symbol: str, order_type: OrderType, price: Decimal) -> None:
        if order_type == OrderType.MARKET_ORDER and price is not None:
            raise InvalidType

        elif order_type == OrderType.LIMIT_ORDER:
            if price is None:
                raise InvalidPrice
            elif price <= 0 and order_type == OrderType.LIMIT_ORDER:
                raise InvalidPrice

        Order._validate_quantity(quantity)
        Order._validate_symbol(symbol)
