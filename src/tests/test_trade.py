from uuid import UUID, uuid4
from src.models.trade import Trade
from datetime import datetime, timezone


def test_create_valid_trade():

    buyer_order_id = uuid4()
    seller_order_id = uuid4()
    quantity = 25
    price = 150
    symbol = "GOOG"

    trade = Trade(symbol, buyer_order_id, seller_order_id, quantity, price)

    assert trade.buyer_order_id == buyer_order_id
    assert trade.seller_order_id == seller_order_id
    assert trade.quantity == quantity
    assert trade.price == price
    assert isinstance(trade.timestamp, datetime)
    assert isinstance(trade.id, UUID)
    assert trade.symbol == symbol

def test_reconstruct_valid_trade():

    buyer_order_id = uuid4()
    seller_order_id = uuid4()
    quantity = 25
    price = 150
    symbol = "GOOG"
    created_at = datetime.now(timezone.utc)
    trade_id = uuid4()

    trade = Trade(symbol, buyer_order_id, seller_order_id, quantity, price, trade_id, created_at)

    assert trade.buyer_order_id == buyer_order_id
    assert trade.seller_order_id == seller_order_id
    assert trade.quantity == quantity
    assert trade.price == price
    assert isinstance(trade.timestamp, datetime)
    assert isinstance(trade.id, UUID)
    assert trade.symbol == symbol
    assert trade.timestamp == created_at
    assert trade.id == trade_id


def test_trade_ids_are_unique():

    buyer_order_id = uuid4()
    seller_order_id = uuid4()
    quantity = 25
    price = 150
    symbol = "GOOG"

    trade1 = Trade(symbol, buyer_order_id, seller_order_id, quantity, price)

    buyer_order_id = uuid4()
    seller_order_id = uuid4()
    quantity = 25
    price = 100
    symbol = "GOOG"

    trade2 = Trade(symbol, buyer_order_id, seller_order_id, quantity, price)

    assert trade1.id != trade2.id
