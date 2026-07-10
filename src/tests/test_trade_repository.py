from src.config.environment_loader import load_environment

load_environment()

from src.persistence.repositories.trade_repository import save_trade, get_trades
from src.persistence.repositories.user_repository import save_user
from src.persistence.repositories.order_repository import save_order
from src.persistence.connection import get_db
from src.models.user import User
from src.models.order import Order
from src.models.enums import OrderType, OrderSide
from src.engine.matching_engine import MatchingEngine
from src.engine.order_book import OrderBook
from uuid import uuid4


def test_save_trade_to_database():

    db = get_db()
    
    amd_order_book = OrderBook("AMD")

    engine = MatchingEngine(amd_order_book)

    buyer_id = uuid4()
    buyer_name = "Adam"

    save_user(db, User(buyer_name, buyer_id))

    seller_id = uuid4()
    seller_name = "Eve"

    save_user(db, User(seller_name, seller_id))

    order_user_id = buyer_id
    quantity = 100
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    order_side = OrderSide.BUY

    buyer_order = Order(order_side, quantity, order_user_id, symbol, price, order_type)

    amd_order_book.add_order(buyer_order)
    save_order(db, buyer_order)

    order_user_id = seller_id
    quantity = 100
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    order_side = OrderSide.SELL

    seller_order = Order(order_side, quantity, order_user_id, symbol, price, order_type)

    amd_order_book.add_order(seller_order)
    save_order(db, seller_order)

    trades = engine.match_limit_order()

    expected_number_of_trades = 1
    assert len(trades) == expected_number_of_trades

    for trade in trades:
        save_trade(db, trade)

    db.execute("DELETE FROM trades;")
    db.execute("DELETE FROM orders;")
    db.execute("DELETE FROM users;")
    db.commit()
    db.close()


def test_get_trades_from_database():

    db = get_db()
    
    amd_order_book = OrderBook("AMD")

    engine = MatchingEngine(amd_order_book)

    buyer_id = uuid4()
    buyer_name = "Adam"

    save_user(db, User(buyer_name, buyer_id))

    seller_id = uuid4()
    seller_name = "Eve"

    save_user(db, User(seller_name, seller_id))

    order_user_id = buyer_id
    quantity = 100
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    order_side = OrderSide.BUY

    buyer_order = Order(order_side, quantity, order_user_id, symbol, price, order_type)

    amd_order_book.add_order(buyer_order)
    save_order(db, buyer_order)

    order_user_id = seller_id
    quantity = 100
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    order_side = OrderSide.SELL

    seller_order = Order(order_side, quantity, order_user_id, symbol, price, order_type)

    amd_order_book.add_order(seller_order)
    save_order(db, seller_order)

    trades = engine.match_limit_order()

    expected_number_of_trades = 1
    assert len(trades) == expected_number_of_trades

    for trade in trades:
        save_trade(db, trade)

    db_trades = get_trades(db)

    assert isinstance(db_trades, list)
    expected_number_of_trades_from_db = 1
    assert len(db_trades) == expected_number_of_trades_from_db

    db.execute("DELETE FROM trades;")
    db.execute("DELETE FROM orders;")
    db.execute("DELETE FROM users;")
    db.commit()
    db.close()