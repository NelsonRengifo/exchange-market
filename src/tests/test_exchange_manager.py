from src.config.environment_loader import load_environment

load_environment()

from src.persistence.connection import get_db
from src.engine.exchange_manager import ExchangeManager
from src.persistence.persistence_manager import PersistenceManager
from src.models.trade import Trade
from src.models.user import User
from src.models.enums import OrderSide, OrderType


# exchange -> engine -> orderbook -> order


def test_route_order_to_correct_orderbook():

    db = get_db()

    exchange = ExchangeManager(PersistenceManager(db))

    user = User("Adam")
    side = OrderSide.BUY
    type = OrderType.LIMIT_ORDER
    quantity = 100
    price = 75
    symbol = "AAPL"

    exchange.submit_order_request(user, side, type, quantity, price, symbol)

    order_book = exchange.engines.get(symbol).order_book

    order = user.open_orders[0]

    assert order.id in order_book.orders_by_id
    assert order_book.find_best_bid() is order
    assert order.price in order_book.buy_levels
    assert order.price * -1 in order_book.buy_prices
    assert order_book.symbol == order.symbol

    db.execute("DELETE FROM orders;")
    db.commit()
    db.close()


def test_different_orders_route_correctly():

    db = get_db()
    
    exchange = ExchangeManager(PersistenceManager(db))

    adam = User("Adam")
    side = OrderSide.BUY
    type = OrderType.LIMIT_ORDER
    quantity = 100
    price = 75
    symbol = "AAPL"

    exchange.submit_order_request(adam, side, type, quantity, price, symbol)

    aapl_order_book = exchange.engines.get(symbol).order_book

    eve = User("Eve")
    side = OrderSide.BUY
    type = OrderType.LIMIT_ORDER
    quantity = 60
    price = 15
    symbol = "META"

    exchange.submit_order_request(eve, side, type, quantity, price, symbol)

    meta_order_book = exchange.engines.get(symbol).order_book

    order_1 = adam.open_orders[0]
    order_2 = eve.open_orders[0]

    assert order_1.id in aapl_order_book.orders_by_id
    assert aapl_order_book.find_best_bid() is order_1
    assert order_1.price in aapl_order_book.buy_levels
    assert order_1.price * -1 in aapl_order_book.buy_prices
    assert aapl_order_book.symbol == order_1.symbol

    aapl_expected_orders = 1
    assert len(aapl_order_book.orders_by_id) == aapl_expected_orders

    assert order_2.id in meta_order_book.orders_by_id
    assert meta_order_book.find_best_bid() is order_2
    assert order_2.price in meta_order_book.buy_levels
    assert order_2.price * -1 in meta_order_book.buy_prices
    assert meta_order_book.symbol == order_2.symbol

    meta_expected_orders = 1
    assert len(meta_order_book.orders_by_id) == meta_expected_orders

    db.execute("DELETE FROM orders;")
    db.commit()
    db.close()


def test_delete_order():

    db = get_db()

    exchange = ExchangeManager(PersistenceManager(db))

    user = User("Adam")
    side = OrderSide.BUY
    type = OrderType.LIMIT_ORDER
    quantity = 100
    price = 75
    symbol = "AAPL"

    exchange.submit_order_request(user, side, type, quantity, price, symbol)

    order = user.open_orders[0]

    exchange.submit_order_deletion(order.id)

    order_book = exchange.engines.get(symbol).order_book

    assert order.id not in order_book.orders_by_id
    assert order.price not in order_book.buy_levels
    assert order_book.find_best_bid() is None
    assert order.price * -1 not in order_book.buy_prices
    assert order.id not in exchange.orders_to_symbol
    assert len(user.open_orders) == 0

    db.close()

def test_multiple_deletions_from_diff_orderbooks():

    db = get_db()

    exchange = ExchangeManager(PersistenceManager(db))

    adam = User("Adam")
    side = OrderSide.SELL
    type = OrderType.LIMIT_ORDER
    quantity = 100
    price = 25
    symbol = "AAPL"

    exchange.submit_order_request(adam, side, type, quantity, price, symbol)

    ask_order_book = exchange.engines.get(symbol).order_book

    ask_order = adam.open_orders[0]

    eve = User("Eve")
    side = OrderSide.BUY
    type = OrderType.LIMIT_ORDER
    quantity = 75
    price = 50
    symbol = "AMD"

    exchange.submit_order_request(eve, side, type, quantity, price, symbol)

    bid_order_book = exchange.engines.get(symbol).order_book

    bid_order = eve.open_orders[0]

    exchange.submit_order_deletion(ask_order.id)
    exchange.submit_order_deletion(bid_order.id)

    assert ask_order.id not in ask_order_book.orders_by_id
    assert ask_order.price not in ask_order_book.sell_levels
    assert ask_order_book.find_best_ask() is None
    assert ask_order.price not in ask_order_book.sell_prices
    assert ask_order.id not in exchange.orders_to_symbol

    assert bid_order.id not in bid_order_book.orders_by_id
    assert bid_order.price not in bid_order_book.buy_levels
    assert bid_order_book.find_best_bid() is None
    assert bid_order.price * -1 not in bid_order_book.buy_prices
    assert bid_order.id not in exchange.orders_to_symbol

    db.close()


def test_exchange_returns_trade():

    db = get_db()
    exchange = ExchangeManager(PersistenceManager(db))

    adam = User("Adam")
    side = OrderSide.SELL
    type = OrderType.LIMIT_ORDER
    quantity = 100
    price = 25
    symbol = "AAPL"

    assert exchange.submit_order_request(adam, side, type, quantity, price, symbol) is None

    eve = User("Eve")
    side = OrderSide.BUY
    type = OrderType.LIMIT_ORDER
    quantity = 100
    price = 50
    symbol = "AAPL"

    trade_list = exchange.submit_order_request(eve, side, type, quantity, price, symbol)

    assert len(trade_list) == 1
    assert isinstance(trade_list[0], Trade)

    db.execute("DELETE FROM trades;")
    db.execute("DELETE FROM orders;")
    db.commit()
    db.close()


def test_orders_with_different_symbols_never_match():

    db = get_db()

    exchange = ExchangeManager(PersistenceManager(db))

    adam = User("Adam")
    side = OrderSide.SELL
    type = OrderType.LIMIT_ORDER
    quantity = 100
    price = 25
    symbol = "AAPL"

    assert exchange.submit_order_request(adam, side, type, quantity, price, symbol) is None

    ask_order = adam.open_orders[0]

    ask_order_book = exchange.engines.get(symbol).order_book

    eve = User("Eve")
    side = OrderSide.BUY
    type = OrderType.LIMIT_ORDER
    quantity = 100
    price = 25
    symbol = "AMD"

    assert exchange.submit_order_request(eve, side, type, quantity, price, symbol) is None

    bid_order = eve.open_orders[0]

    bid_order_book = exchange.engines.get(bid_order.symbol).order_book

    assert ask_order.id in ask_order_book.orders_by_id
    assert bid_order.id in bid_order_book.orders_by_id

    db.execute("DELETE FROM orders;")
    db.commit()
    db.close()
