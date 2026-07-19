from src.config.environment_loader import load_environment

load_environment()

from src.persistence.connection import get_db
from src.cli.commands import Commands
from src.engine.exchange_manager import ExchangeManager
from src.persistence.persistence_manager import PersistenceManager
from src.models.user import User
import pytest


def test_buy_stock_flow():

    db = get_db()
    exchange = ExchangeManager(PersistenceManager(db))

    user = User("Adam")

    command = Commands(exchange)

    payload = {"symbol": "AMD", "price": 75, "quantity": 100}

    result = command.buy_stock(user, payload)

    assert result is None

    order_book = exchange.engines.get("AMD").order_book

    assert len(order_book.orders_by_id) == 1
    assert len(exchange.orders_to_symbol) == 1
    assert len(exchange.orders_to_user) == 1
    assert len(exchange.orders_by_id) == 1
    assert len(user.open_orders) == 1
    assert len(user.trades) == 0

    db.execute("DELETE FROM orders;")
    db.commit()
    db.close()

def test_sell_stock_flow():

    db = get_db()

    exchange = ExchangeManager(PersistenceManager(db))

    user = User("Adam")

    command = Commands(exchange)

    payload = {"symbol": "META", "price": 75, "quantity": 100}

    result = command.sell_stock(user, payload)

    assert result is None

    order_book = exchange.engines.get("META").order_book

    assert len(order_book.orders_by_id) == 1
    assert len(exchange.orders_to_symbol) == 1
    assert len(exchange.orders_to_user) == 1
    assert len(exchange.orders_by_id) == 1
    assert len(user.open_orders) == 1
    assert len(user.trades) == 0

    db.execute("DELETE FROM orders;")
    db.commit()
    db.close()


def test_limit_trade_occurs():

    db = get_db()

    exchange = ExchangeManager(PersistenceManager(db))

    buyer = User("Adam")
    seller = User("Eve")

    command = Commands(exchange)

    payload = {"symbol": "AMD", "price": 75, "quantity": 100}

    assert command.buy_stock(buyer, payload) is None

    result = command.sell_stock(seller, payload)

    assert result is not None
    assert len(buyer.trades) == 1
    assert len(buyer.completed_orders) == 1
    assert len(seller.trades) == 1
    assert len(seller.completed_orders) == 1

    db.execute("DELETE FROM trades;")
    db.execute("DELETE FROM orders;")
    db.commit()
    db.close()


def test_market_trade_occurs():

    db = get_db()

    exchange = ExchangeManager(PersistenceManager(db))

    buyer = User("Adam")
    seller = User("Eve")

    command = Commands(exchange)

    payload = {"symbol": "AMD", "price": 75, "quantity": 100}
    
    assert command.buy_stock(buyer, payload) is None

    payload = {"symbol": "AMD", "price": None, "quantity": 100}

    result = command.sell_stock(seller, payload)

    assert result is not None
    assert len(buyer.trades) == 1
    assert len(buyer.completed_orders) == 1
    assert len(seller.trades) == 1
    assert len(seller.completed_orders) == 1

    db.execute("DELETE FROM trades;")
    db.execute("DELETE FROM orders;")
    db.commit()
    db.close()


def test_buy_stock_of_market_order():

    db = get_db()

    exchange = ExchangeManager(PersistenceManager(db))

    user = User("Adam")

    command = Commands(exchange)

    payload = {"symbol": "AMD", "price": None, "quantity": 100}

    assert command.buy_stock(user, payload) is None

    order_book = exchange.engines.get("AMD").order_book

    assert len(order_book.orders_by_id) == 0
    assert len(exchange.orders_to_symbol) == 0
    assert len(exchange.orders_to_user) == 0
    assert len(exchange.orders_by_id) == 0
    assert len(user.open_orders) == 0
    assert len(user.trades) == 0

    db.execute("DELETE FROM orders;")
    db.commit()
    db.close()


def test_sell_stock_of_market_order():

    db = get_db()

    exchange = ExchangeManager(PersistenceManager(db))

    user = User("Adam")

    command = Commands(exchange)

    payload = {"symbol": "AMD", "price": None, "quantity": 100}

    assert command.sell_stock(user, payload) is None

    order_book = exchange.engines.get("AMD").order_book

    assert len(order_book.orders_by_id) == 0
    assert len(exchange.orders_to_symbol) == 0
    assert len(exchange.orders_to_user) == 0
    assert len(exchange.orders_by_id) == 0
    assert len(user.open_orders) == 0
    assert len(user.trades) == 0

    db.execute("DELETE FROM orders;")
    db.commit()
    db.close()


def test_view_open_orders():

    db = get_db()

    exchange = ExchangeManager(PersistenceManager(db))

    buyer = User("Adam")

    command = Commands(exchange)

    payload = {"symbol": "AMD", "price": 75, "quantity": 100}

    command.buy_stock(buyer, payload)

    command.view_open_orders(buyer)

    db.execute("DELETE FROM orders;")
    db.commit()
    db.close()


def test_view_completed_orders():

    db = get_db()

    exchange = ExchangeManager(PersistenceManager(db))

    buyer = User("Adam")
    seller = User("Eve")

    command = Commands(exchange)

    payload = {"symbol": "AMD", "price": 75, "quantity": 100}
    
    command.buy_stock(buyer, payload)

    command.sell_stock(seller, payload)

    command.view_completed_orders(buyer)
    command.view_completed_orders(seller)

    db.execute("DELETE FROM trades;")
    db.execute("DELETE FROM orders;")
    db.commit()
    db.close()


def test_view_trade_orders():

    db = get_db()

    exchange = ExchangeManager(PersistenceManager(db))

    buyer = User("Adam")
    seller = User("Eve")

    command = Commands(exchange)

    payload = {"symbol": "AMD", "price": 75, "quantity": 100}

    assert command.buy_stock(buyer, payload) is None

    command.sell_stock(seller, payload)

    command.view_trades(buyer)
    command.view_trades(seller)

    db.execute("DELETE FROM trades;")
    db.execute("DELETE FROM orders;")
    db.commit()
    db.close()


def test_view_order_book():

    db = get_db()

    exchange = ExchangeManager(PersistenceManager(db))

    command = Commands(exchange)

    command.view_order_book("GOOG")

    db.close()


def test_cancel_order():

    db = get_db()

    exchange = ExchangeManager(PersistenceManager(db))

    buyer = User("Adam")

    command = Commands(exchange)

    payload = {"symbol": "AMD", "price": 75, "quantity": 100}
    
    command.buy_stock(buyer, payload)

    order_book = exchange.engines.get("AMD").order_book

    order = list(order_book.orders_by_id.values())[0]

    command.cancel_order(order.id)

    assert len(order_book.orders_by_id) == 0
    assert len(exchange.orders_to_symbol) == 0
    assert len(exchange.orders_to_user) == 0
    assert len(exchange.orders_by_id) == 0
    assert len(buyer.open_orders) == 0
    assert len(buyer.trades) == 0

    db.close()
    