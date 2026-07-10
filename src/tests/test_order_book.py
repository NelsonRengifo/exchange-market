from src.engine.order_book import OrderBook
from src.models.order import Order
from collections import defaultdict
from src.models.enums import OrderSide, OrderType
from uuid import uuid4


def test_create_valid_order_book():

    symbol = "AMZN"

    amzn_order_book = OrderBook(symbol)

    assert amzn_order_book.symbol == symbol
    assert isinstance(amzn_order_book.buy_levels, defaultdict)
    assert isinstance(amzn_order_book.sell_levels, defaultdict)
    assert isinstance(amzn_order_book.orders_by_id, dict)
    assert isinstance(amzn_order_book.buy_prices, list)
    assert isinstance(amzn_order_book.sell_prices, list)


def test_single_buy_order_becomes_best_bid():

    symbol = "AMZN"
    amzn_order_book = OrderBook(symbol)

    order_quantity = 100
    order_side = OrderSide.BUY
    order_price = 50
    order_user_id = uuid4()
    order_symbol = "AMZN"
    order_type = OrderType.LIMIT_ORDER
    order = Order(order_side, order_quantity, order_user_id, order_symbol, order_price, order_type)

    amzn_order_book.add_order(order)

    assert amzn_order_book.find_best_bid() is order


def test_single_sell_order_becomes_best_ask():

    symbol = "AMZN"
    amzn_order_book = OrderBook(symbol)

    order_quantity = 100
    order_side = OrderSide.SELL
    order_price = 50
    order_user_id = uuid4()
    order_symbol = "AMZN"
    order_type = OrderType.LIMIT_ORDER
    order = Order(order_side, order_quantity, order_user_id, order_symbol, order_price, order_type)

    amzn_order_book.add_order(order)

    assert amzn_order_book.find_best_ask() is order


def test_add_order_inserts_order_into_orders_by_id():

    symbol = "AMZN"
    amzn_order_book = OrderBook(symbol)

    order_quantity = 100
    order_side = OrderSide.SELL
    order_price = 50
    order_user_id = uuid4()
    order_symbol = "AMZN"
    order_type = OrderType.LIMIT_ORDER
    order = Order(order_side, order_quantity, order_user_id, order_symbol, order_price, order_type)

    amzn_order_book.add_order(order)

    assert order.id in amzn_order_book.orders_by_id


def test_highest_bid_wins():

    symbol = "AMZN"
    amzn_order_book = OrderBook(symbol)

    order_quantity = 100
    order_side = OrderSide.BUY
    order_price = 50
    order_user_id = uuid4()
    order_symbol = "AMZN"
    order_type = OrderType.LIMIT_ORDER
    order1 = Order(order_side, order_quantity, order_user_id, order_symbol, order_price, order_type)

    order_quantity = 100
    order_side = OrderSide.BUY
    order_price = 95
    order_user_id = uuid4()
    order_symbol = "AMZN"
    order_type = OrderType.LIMIT_ORDER
    order2 = Order(order_side, order_quantity, order_user_id, order_symbol, order_price, order_type)

    amzn_order_book.add_order(order1)
    amzn_order_book.add_order(order2)  # highest buy order

    assert amzn_order_book.find_best_bid() is order2


def test_lowest_ask_wins():

    symbol = "AMZN"
    amzn_order_book = OrderBook(symbol)

    order_quantity = 100
    order_side = OrderSide.SELL
    order_price = 50
    order_user_id = uuid4()
    order_symbol = "AMZN"
    order_type = OrderType.LIMIT_ORDER
    order1 = Order(order_side, order_quantity, order_user_id, order_symbol, order_price, order_type)

    order_quantity = 100
    order_side = OrderSide.SELL
    order_price = 100
    order_user_id = uuid4()
    order_symbol = "AMZN"
    order_type = OrderType.LIMIT_ORDER
    order2 = Order(order_side, order_quantity, order_user_id, order_symbol, order_price, order_type)

    amzn_order_book.add_order(order1)
    amzn_order_book.add_order(order2)

    assert amzn_order_book.find_best_ask() is order1


def test_price_time_priority_for_buys():

    symbol = "AMZN"
    amzn_order_book = OrderBook(symbol)

    order_quantity = 100
    order_side = OrderSide.BUY
    order_price = 100
    order_user_id = uuid4()
    order_symbol = "AMZN"
    order_type = OrderType.LIMIT_ORDER
    order1 = Order(order_side, order_quantity, order_user_id, order_symbol, order_price, order_type)

    order_quantity = 100
    order_side = OrderSide.BUY
    order_price = 100
    order_user_id = uuid4()
    order_symbol = "AMZN"
    order_type = OrderType.LIMIT_ORDER
    order2 = Order(order_side, order_quantity, order_user_id, order_symbol, order_price, order_type)

    order_quantity = 100
    order_side = OrderSide.BUY
    order_price = 100
    order_user_id = uuid4()
    order_symbol = "AMZN"
    order_type = OrderType.LIMIT_ORDER
    order3 = Order(order_side, order_quantity, order_user_id, order_symbol, order_price, order_type)

    amzn_order_book.add_order(order1)
    amzn_order_book.add_order(order2)
    amzn_order_book.add_order(order3)

    assert amzn_order_book.find_best_bid() is order1


def test_price_time_priority_for_asks():

    symbol = "AMZN"
    amzn_order_book = OrderBook(symbol)

    order_quantity = 100
    order_side = OrderSide.SELL
    order_price = 75
    order_user_id = uuid4()
    order_symbol = "AMZN"
    order_type = OrderType.LIMIT_ORDER
    order1 = Order(order_side, order_quantity, order_user_id, order_symbol, order_price, order_type)

    order_quantity = 100
    order_side = OrderSide.SELL
    order_price = 25
    order_user_id = uuid4()
    order_symbol = "AMZN"
    order_type = OrderType.LIMIT_ORDER
    order2 = Order(order_side, order_quantity, order_user_id, order_symbol, order_price, order_type)

    order_quantity = 100
    order_side = OrderSide.SELL
    order_price = 30
    order_user_id = uuid4()
    order_symbol = "AMZN"
    order_type = OrderType.LIMIT_ORDER
    order3 = Order(order_side, order_quantity, order_user_id, order_symbol, order_price, order_type)

    amzn_order_book.add_order(order1)
    amzn_order_book.add_order(order2)
    amzn_order_book.add_order(order3)

    assert amzn_order_book.find_best_ask() is order2


def test_remove_order():

    symbol = "AMZN"
    amzn_order_book = OrderBook(symbol)

    order_quantity = 100
    order_side = OrderSide.BUY
    order_price = 75
    order_user_id = uuid4()
    order_symbol = "AMZN"
    order_type = OrderType.LIMIT_ORDER
    order1 = Order(order_side, order_quantity, order_user_id, order_symbol, order_price, order_type)

    amzn_order_book.add_order(order1)
    amzn_order_book.remove_order(order1.id)

    assert order1.id not in amzn_order_book.orders_by_id
    assert order1 not in amzn_order_book.buy_levels[order1.price]
    assert len(amzn_order_book.buy_levels.get(order1.price)) == 0   # removes order price key


def test_removing_order_that_does_not_exists_does_not_crash():

    random_order_id = uuid4()

    symbol = "AMZN"
    amzn_order_book = OrderBook(symbol)

    amzn_order_book.remove_order(random_order_id)


def test_removing_order_preserves_other_orders_at_same_price():

    symbol = "AMZN"
    amzn_order_book = OrderBook(symbol)

    order_quantity = 100
    order_side = OrderSide.BUY
    order_price = 100
    order_user_id = uuid4()
    order_symbol = "AMZN"
    order_type = OrderType.LIMIT_ORDER
    order1 = Order(order_side, order_quantity, order_user_id, order_symbol, order_price, order_type)

    order_quantity = 100
    order_side = OrderSide.BUY
    order_price = 100
    order_user_id = uuid4()
    order_symbol = "AMZN"
    order_type = OrderType.LIMIT_ORDER
    order2 = Order(order_side, order_quantity, order_user_id, order_symbol, order_price, order_type)

    amzn_order_book.add_order(order1)
    amzn_order_book.add_order(order2)

    amzn_order_book.remove_order(order2.id)

    assert order2.id not in amzn_order_book.orders_by_id
    assert order2 not in amzn_order_book.buy_levels[order2.price]

    assert order1.id in amzn_order_book.orders_by_id
    assert order1 in amzn_order_book.buy_levels[order1.price]

    assert len(amzn_order_book.buy_levels[order1.price]) > 0


def test_removing_best_bid_promotes_next_best_bid():

    symbol = "AMZN"
    amzn_order_book = OrderBook(symbol)

    order_quantity = 100
    order_side = OrderSide.BUY
    order_price = 100
    order_user_id = uuid4()
    order_symbol = "AMZN"
    order_type = OrderType.LIMIT_ORDER
    order1 = Order(order_side, order_quantity, order_user_id, order_symbol, order_price, order_type)

    order_quantity = 100
    order_side = OrderSide.BUY
    order_price = 25
    order_user_id = uuid4()
    order_symbol = "AMZN"
    order_type = OrderType.LIMIT_ORDER
    order2 = Order(order_side, order_quantity, order_user_id, order_symbol, order_price, order_type)

    amzn_order_book.add_order(order1)  # best bid
    amzn_order_book.add_order(order2)  # second best bid

    amzn_order_book.remove_order(order1.id)

    assert amzn_order_book.find_best_bid() is order2


def test_find_best_bid_handles_no_order_found():

    symbol = "AMZN"
    amzn_order_book = OrderBook(symbol)

    assert amzn_order_book.find_best_bid() is None


def test_find_best_ask_handles_no_order_found():

    symbol = "AMZN"
    amzn_order_book = OrderBook(symbol)

    assert amzn_order_book.find_best_ask() is None
