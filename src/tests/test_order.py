from src.models.order import Order
from src.models.enums import OrderSide, OrderType, OrderStatus
from src.exceptions.order_exceptions import (InvalidPrice, InvalidQuantity, InvalidSymbol)
from uuid import UUID, uuid4
from datetime import datetime, timezone
import pytest


def test_create_valid_limit_order():

    user_id = uuid4()
    quantity = 100
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    order_side = OrderSide.BUY

    order = Order(order_side, quantity, user_id, symbol, price, order_type)

    assert order.side == OrderSide.BUY
    assert order.original_quantity == quantity
    assert order.remaining_quantity == quantity
    assert order.price == price
    assert isinstance(order.timestamp, datetime)
    assert isinstance(order.id, UUID)
    assert order.user_id == user_id
    assert order.symbol == symbol
    assert order.order_type == OrderType.LIMIT_ORDER


def test_create_valid_market_order():

    user_id = uuid4()
    quantity = 100
    price = None
    symbol = "AMD"
    order_type = OrderType.MARKET_ORDER
    order_side = OrderSide.BUY

    order = Order(order_side, quantity, user_id, symbol, price, order_type)

    assert order.side == OrderSide.BUY
    assert order.original_quantity == quantity
    assert order.remaining_quantity == quantity
    assert order.price == price
    assert isinstance(order.timestamp, datetime)
    assert isinstance(order.id, UUID)
    assert order.user_id == user_id
    assert order.symbol == symbol
    assert order.order_type == OrderType.MARKET_ORDER


def test_reconstruct_valid_limit_order():
    
    user_id = uuid4()
    original_quantity = 100
    remaining_quantity = 75
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    order_side = OrderSide.BUY
    created_at = datetime.now(timezone.utc)
    order_id = uuid4()
    order_status = OrderStatus.PARTIALLY_FILLED

    order = Order(
        order_side,
        original_quantity,
        user_id,
        symbol,
        price,
        order_type,
        remaining_quantity,
        created_at,
        order_id,
        order_status
        )

    assert order.side == OrderSide.BUY
    assert order.original_quantity == original_quantity
    assert order.remaining_quantity == remaining_quantity
    assert order.price == price
    assert isinstance(order.timestamp, datetime)
    assert isinstance(order.id, UUID)
    assert order.user_id == user_id
    assert order.symbol == symbol
    assert order.order_type == OrderType.LIMIT_ORDER
    assert order.timestamp == created_at
    assert order.id == order_id
    assert order.status == order_status

def test_reconstruct_valid_market_order():
    
    user_id = uuid4()
    original_quantity = 100
    remaining_quantity = 100
    price = None
    symbol = "AMD"
    order_type = OrderType.MARKET_ORDER
    order_side = OrderSide.BUY
    created_at = datetime.now(timezone.utc)
    order_id = uuid4()
    order_status = OrderStatus.OPEN

    order = Order(
        order_side,
        original_quantity,
        user_id,
        symbol,
        price,
        order_type,
        remaining_quantity,
        created_at,
        order_id,
        order_status
        )

    assert order.side == OrderSide.BUY
    assert order.original_quantity == original_quantity
    assert order.remaining_quantity == remaining_quantity
    assert order.price == price
    assert isinstance(order.timestamp, datetime)
    assert isinstance(order.id, UUID)
    assert order.user_id == user_id
    assert order.symbol == symbol
    assert order.order_type == OrderType.MARKET_ORDER
    assert order.timestamp == created_at
    assert order.id == order_id
    assert order.status == order_status


def test_prevent_invalid_price():

    user_id = uuid4()
    quantity = 100
    price = -1
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    order_side = OrderSide.BUY

    with pytest.raises(InvalidPrice):
        Order(order_side, quantity, user_id, symbol, price, order_type)


def test_prevent_invalid_quantity():

    user_id = uuid4()
    quantity = 0
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    order_side = OrderSide.BUY

    with pytest.raises(InvalidQuantity):
        Order(order_side, quantity, user_id, symbol, price, order_type)


def test_prevent_invalid_symbol():

    user_id = uuid4()
    quantity = 100
    price = None
    symbol = "XYZ"
    order_type = OrderType.MARKET_ORDER
    order_side = OrderSide.BUY

    with pytest.raises(InvalidSymbol):
        Order(order_side, quantity, user_id, symbol, price, order_type)


def test_order_id_is_unique():

    user_id = uuid4()
    quantity = 100
    price = None
    symbol = "AMD"
    order_type = OrderType.MARKET_ORDER
    order_side = OrderSide.BUY

    order1 = Order(order_side, quantity, user_id, symbol, price, order_type)

    user_id = uuid4()
    quantity = 100
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    order_side = OrderSide.SELL

    order2 = Order(order_side, quantity, user_id, symbol, price, order_type)

    assert order1.id != order2.id
