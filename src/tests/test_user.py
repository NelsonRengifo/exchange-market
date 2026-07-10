from src.config.environment_loader import load_environment

load_environment()

from src.models.user import User
from src.models.enums import OrderSide, OrderType, OrderStatus
from src.persistence.connection import get_db
from src.engine.exchange_manager import ExchangeManager
from src.persistence.persistence_manager import PersistenceManager

from uuid import UUID, uuid4


def test_create_user_profile():

    name = "Adam"

    user = User(name)

    assert user.name == name
    assert isinstance(user.user_id, UUID)
    assert len(user.open_orders) == 0
    assert len(user.completed_orders) == 0
    assert len(user.trades) == 0

def test_reconstruct_user_profile():

    name = "Adam"
    user_id = uuid4()

    user = User(name, user_id)

    assert user.name == name
    assert user.user_id == user_id


def test_submit_order_adds_to_open_orders():

    db = get_db()
    exchange = ExchangeManager(PersistenceManager(db))

    user = User("Adam")
    side = OrderSide.BUY
    type = OrderType.LIMIT_ORDER
    quantity = 100
    price = 75
    symbol = "AAPL"

    exchange.submit_order_request(user, side, type, quantity, price, symbol)

    assert len(user.open_orders) == 1
    assert len(user.completed_orders) == 0
    assert len(user.trades) == 0

    db.execute("DELETE FROM orders;")
    db.commit()
    db.close()


def test_filled_orders_update_correctly():

    db = get_db()
    exchange = ExchangeManager(PersistenceManager(db))

    adam = User("Adam")
    side = OrderSide.BUY
    type = OrderType.LIMIT_ORDER
    quantity = 100
    price = 75
    symbol = "AAPL"

    exchange.submit_order_request(adam, side, type, quantity, price, symbol)

    eve = User("Eve")
    side = OrderSide.SELL
    type = OrderType.LIMIT_ORDER
    quantity = 100
    price = 75
    symbol = "AAPL"

    exchange.submit_order_request(eve, side, type, quantity, price, symbol)

    assert len(adam.open_orders) == 0
    assert len(adam.completed_orders) == 1
    assert len(adam.trades) == 1

    assert len(eve.open_orders) == 0
    assert len(eve.completed_orders) == 1
    assert len(eve.trades) == 1

    db.execute("DELETE FROM trades;")
    db.execute("DELETE FROM orders;")
    db.commit()
    db.close()


def test_partially_filled_orders_remain_open():

    db = get_db()
    exchange = ExchangeManager(PersistenceManager(db))

    adam = User("Adam")
    side = OrderSide.BUY
    type = OrderType.LIMIT_ORDER
    quantity = 100
    price = 75
    symbol = "AAPL"

    exchange.submit_order_request(adam, side, type, quantity, price, symbol)

    eve = User("Eve")
    side = OrderSide.SELL
    type = OrderType.LIMIT_ORDER
    quantity = 50
    price = 75
    symbol = "AAPL"

    exchange.submit_order_request(eve, side, type, quantity, price, symbol)

    assert len(adam.open_orders) == 1
    assert len(adam.completed_orders) == 0
    assert len(adam.trades) == 1
    assert adam.open_orders[0].status == OrderStatus.PARTIALLY_FILLED

    assert len(eve.open_orders) == 0
    assert len(eve.completed_orders) == 1
    assert len(eve.trades) == 1

    db.execute("DELETE FROM trades;")
    db.execute("DELETE FROM orders;")
    db.commit()
    db.close()

def test_market_orders_never_stay_open():

    db = get_db()
    exchange = ExchangeManager(PersistenceManager(db))

    adam = User("Adam")
    side = OrderSide.BUY
    type = OrderType.LIMIT_ORDER
    quantity = 100
    price = 75
    symbol = "AAPL"

    exchange.submit_order_request(adam, side, type, quantity, price, symbol)

    eve = User("Eve")
    side = OrderSide.SELL
    type = OrderType.MARKET_ORDER
    quantity = 50
    price = None
    symbol = "AAPL"

    exchange.submit_order_request(eve, side, type, quantity, price, symbol)

    assert len(adam.open_orders) == 1
    assert len(adam.completed_orders) == 0
    assert len(adam.trades) == 1

    assert len(eve.open_orders) == 0
    assert len(eve.completed_orders) == 1
    assert len(eve.trades) == 1

    db.execute("DELETE FROM trades;")
    db.execute("DELETE FROM orders;")
    db.commit()
    db.close()
