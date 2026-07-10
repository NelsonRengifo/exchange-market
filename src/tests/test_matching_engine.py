from src.models.order import Order
from src.models.enums import OrderSide, OrderStatus, OrderType
from src.engine.matching_engine import MatchingEngine
from src.engine.order_book import OrderBook
from uuid import uuid4


def test_limit_order_trade():

    user_id = uuid4()
    quantity = 100
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    bid_order = Order(OrderSide.BUY, quantity, user_id, symbol, price, order_type)

    user_id = uuid4()
    quantity = 100
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    ask_order = Order(OrderSide.SELL, quantity, user_id, symbol, price, order_type)

    amd_order_book = OrderBook("AMD")
    amd_order_book.add_order(bid_order)
    amd_order_book.add_order(ask_order)

    engine = MatchingEngine(amd_order_book)

    trades = engine.match_limit_order()

    assert trades is not None
    # print(trades[0])


def test_buy_market_order_trade():

    user_id = uuid4()
    quantity = 100
    price = None
    symbol = "AMD"
    order_type = OrderType.MARKET_ORDER
    bid_order = Order(OrderSide.BUY, quantity, user_id, symbol, price, order_type)

    user_id = uuid4()
    quantity = 100
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    ask_order = Order(OrderSide.SELL, quantity, user_id, symbol, price, order_type)

    amd_order_book = OrderBook("AMD")
    amd_order_book.add_order(ask_order)

    engine = MatchingEngine(amd_order_book)

    trades = engine.match_market_order(bid_order)

    assert trades is not None
    # print(trades[0])


def test_sell_market_order_trade():

    user_id = uuid4()
    quantity = 100
    price = None
    symbol = "AMD"
    order_type = OrderType.MARKET_ORDER
    ask_order = Order(OrderSide.SELL, quantity, user_id, symbol, price, order_type)

    user_id = uuid4()
    quantity = 100
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    bid_order = Order(OrderSide.BUY, quantity, user_id, symbol, price, order_type)

    amd_order_book = OrderBook("AMD")
    amd_order_book.add_order(bid_order)

    engine = MatchingEngine(amd_order_book)

    trades = engine.match_market_order(ask_order)

    assert trades is not None
    # print(trades[0])


def test_partial_fill_buy_market_order():

    user_id = uuid4()
    quantity = 100
    price = None
    symbol = "AMD"
    order_type = OrderType.MARKET_ORDER
    bid_order = Order(OrderSide.BUY, quantity, user_id, symbol, price, order_type)

    user_id = uuid4()
    quantity = 50
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    ask_order = Order(OrderSide.SELL, quantity, user_id, symbol, price, order_type)

    amd_order_book = OrderBook("AMD")
    amd_order_book.add_order(ask_order)

    engine = MatchingEngine(amd_order_book)

    trades = engine.match_market_order(bid_order)

    assert trades is not None
    assert trades[0].quantity == ask_order.original_quantity
    market_order_expected_remaining_quantity = 50
    assert bid_order.remaining_quantity == market_order_expected_remaining_quantity
    assert bid_order.status == OrderStatus.PARTIALLY_FILLED
    assert ask_order.id not in amd_order_book.orders_by_id
    assert amd_order_book.find_best_ask() is None
    # print(trades[0])


def test_partial_fill_sell_market_order():

    user_id = uuid4()
    quantity = 100
    price = None
    symbol = "AMD"
    order_type = OrderType.MARKET_ORDER
    ask_order = Order(OrderSide.SELL, quantity, user_id, symbol, price, order_type)

    user_id = uuid4()
    quantity = 50
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    bid_order = Order(OrderSide.BUY, quantity, user_id, symbol, price, order_type)

    amd_order_book = OrderBook("AMD")
    amd_order_book.add_order(bid_order)

    engine = MatchingEngine(amd_order_book)

    trades = engine.match_market_order(ask_order)

    assert trades is not None
    assert trades[0].quantity == bid_order.original_quantity
    market_order_expected_remaining_quantity = 50
    assert ask_order.remaining_quantity == market_order_expected_remaining_quantity
    assert ask_order.status == OrderStatus.PARTIALLY_FILLED
    assert bid_order.id not in amd_order_book.orders_by_id
    assert amd_order_book.find_best_bid() is None
    # print(trades[0])


def test_multiple_resting_orders():

    user_id = uuid4()
    quantity = 100
    price = None
    symbol = "AMD"
    order_type = OrderType.MARKET_ORDER
    bid_order = Order(OrderSide.BUY, quantity, user_id, symbol, price, order_type)

    user_id = uuid4()
    quantity = 50
    price = 80
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    ask_order_1 = Order(OrderSide.SELL, quantity, user_id, symbol, price, order_type)

    user_id = uuid4()
    quantity = 25
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    ask_order_2 = Order(OrderSide.SELL, quantity, user_id, symbol, price, order_type)

    user_id = uuid4()
    quantity = 25
    price = 77
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    ask_order_3 = Order(OrderSide.SELL, quantity, user_id, symbol, price, order_type)

    amd_order_book = OrderBook("AMD")
    amd_order_book.add_order(ask_order_1)
    amd_order_book.add_order(ask_order_2)
    amd_order_book.add_order(ask_order_3)

    engine = MatchingEngine(amd_order_book)

    trades = engine.match_market_order(bid_order)

    expected_num_of_trades = 3
    assert len(trades) == expected_num_of_trades
    market_order_expected_remaining_quantity = 0
    assert bid_order.remaining_quantity == market_order_expected_remaining_quantity
    assert bid_order.status == OrderStatus.FILLED
    assert ask_order_1.id not in amd_order_book.orders_by_id
    assert ask_order_2.id not in amd_order_book.orders_by_id
    assert ask_order_3.id not in amd_order_book.orders_by_id
    assert amd_order_book.find_best_ask() is None

    # for trade in trades:
    #     print(trade)


def test_market_order_with_empty_book():

    user_id = uuid4()
    quantity = 100
    price = None
    symbol = "AMD"
    order_type = OrderType.MARKET_ORDER
    bid_order = Order(OrderSide.BUY, quantity, user_id, symbol, price, order_type)

    amd_order_book = OrderBook("AMD")

    engine = MatchingEngine(amd_order_book)

    trades = engine.match_market_order(bid_order)

    assert trades is None


def test_partial_fill_buy_order():

    user_id = uuid4()
    quantity = 100
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    bid_order = Order(OrderSide.BUY, quantity, user_id, symbol, price, order_type)

    user_id = uuid4()
    quantity = 25
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    ask_order = Order(OrderSide.SELL, quantity, user_id, symbol, price, order_type)

    amd_order_book = OrderBook("AMD")
    amd_order_book.add_order(bid_order)
    amd_order_book.add_order(ask_order)

    engine = MatchingEngine(amd_order_book)
    trades = engine.match_limit_order()

    assert ask_order.id not in amd_order_book.orders_by_id
    assert amd_order_book.find_best_ask() is None
    assert len(amd_order_book.sell_levels) == 0
    assert len(amd_order_book.sell_prices) == 0

    assert bid_order.id in amd_order_book.orders_by_id
    assert bid_order is amd_order_book.find_best_bid()
    assert bid_order.price * -1 in amd_order_book.buy_prices  # MAX HEAP (PRICES ARE NEGATIVE)
    assert bid_order.price in amd_order_book.buy_levels
    assert bid_order.status == OrderStatus.PARTIALLY_FILLED

    bid_order_expected_remaining_quantity = 75
    assert bid_order.remaining_quantity == bid_order_expected_remaining_quantity

    trade_expected_quantity = 25
    assert trades[0].quantity == trade_expected_quantity
    # print(trade[0])


def test_partial_fill_sell_order():

    user_id = uuid4()
    quantity = 25
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    bid_order = Order(OrderSide.BUY, quantity, user_id, symbol, price, order_type)

    user_id = uuid4()
    quantity = 100
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    ask_order = Order(OrderSide.SELL, quantity, user_id, symbol, price, order_type)

    amd_order_book = OrderBook("AMD")
    amd_order_book.add_order(bid_order)
    amd_order_book.add_order(ask_order)

    engine = MatchingEngine(amd_order_book)
    trades = engine.match_limit_order()

    assert bid_order.id not in amd_order_book.orders_by_id
    assert amd_order_book.find_best_bid() is None
    assert len(amd_order_book.buy_levels) == 0
    assert len(amd_order_book.buy_prices) == 0

    assert ask_order.id in amd_order_book.orders_by_id
    assert ask_order is amd_order_book.find_best_ask()
    assert ask_order.price in amd_order_book.sell_prices
    assert ask_order.price in amd_order_book.sell_levels
    assert ask_order.status == OrderStatus.PARTIALLY_FILLED

    ask_order_expected_remaining_quantity = 75
    assert ask_order.remaining_quantity == ask_order_expected_remaining_quantity

    trade_expected_quantity = 25
    assert trades[0].quantity == trade_expected_quantity

    # print(trades[0])


def test_multiple_trades_against_single_buy_order():

    user_id = uuid4()
    quantity = 100
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    bid_order = Order(OrderSide.BUY, quantity, user_id, symbol, price, order_type)

    user_id = uuid4()
    quantity = 25
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    ask_order_1 = Order(OrderSide.SELL, quantity, user_id, symbol, price, order_type)

    user_id = uuid4()
    quantity = 25
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    ask_order_2 = Order(OrderSide.SELL, quantity, user_id, symbol, price, order_type)

    user_id = uuid4()
    quantity = 50
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    ask_order_3 = Order(OrderSide.SELL, quantity, user_id, symbol, price, order_type)

    amd_order_book = OrderBook("AMD")
    amd_order_book.add_order(bid_order)
    amd_order_book.add_order(ask_order_1)
    amd_order_book.add_order(ask_order_2)
    amd_order_book.add_order(ask_order_3)

    engine = MatchingEngine(amd_order_book)
    trades = engine.match_limit_order()

    total_expected_trades = 3
    assert len(trades) == total_expected_trades

    assert bid_order.id not in amd_order_book.orders_by_id
    assert amd_order_book.find_best_bid() is None
    assert len(amd_order_book.buy_levels) == 0
    assert len(amd_order_book.buy_prices) == 0

    assert ask_order_1.id not in amd_order_book.orders_by_id
    assert ask_order_2.id not in amd_order_book.orders_by_id
    assert ask_order_3.id not in amd_order_book.orders_by_id
    assert amd_order_book.find_best_ask() is None
    assert len(amd_order_book.sell_levels) == 0
    assert len(amd_order_book.sell_prices) == 0

    # for trade in trades:
    #     print(trade)


def test_no_trade_when_prices_do_not_cross():

    user_id = uuid4()
    quantity = 100
    price = 50
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    bid_order = Order(OrderSide.BUY, quantity, user_id, symbol, price, order_type)

    user_id = uuid4()
    quantity = 100
    price = 95
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    ask_order = Order(OrderSide.SELL, quantity, user_id, symbol, price, order_type)

    amd_order_book = OrderBook("AMD")
    amd_order_book.add_order(bid_order)
    amd_order_book.add_order(ask_order)

    engine = MatchingEngine(amd_order_book)
    trades = engine.match_limit_order()

    assert trades is None

    assert ask_order.id in amd_order_book.orders_by_id
    assert ask_order is amd_order_book.find_best_ask()
    assert ask_order.price in amd_order_book.sell_prices
    assert ask_order.price in amd_order_book.sell_levels
    assert ask_order.status == OrderStatus.OPEN
    assert ask_order.original_quantity == ask_order.remaining_quantity

    assert bid_order.id in amd_order_book.orders_by_id
    assert bid_order is amd_order_book.find_best_bid()
    assert bid_order.price * -1 in amd_order_book.buy_prices  # MAX HEAP (PRICES ARE NEGATIVE)
    assert bid_order.price in amd_order_book.buy_levels
    assert bid_order.status == OrderStatus.OPEN
    assert bid_order.original_quantity == bid_order.remaining_quantity


def test_price_time_priority_is_respected_during_matching():

    user_id = uuid4()
    quantity = 100
    price = 90
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    bid_order_1 = Order(OrderSide.BUY, quantity, user_id, symbol, price, order_type)

    user_id = uuid4()
    quantity = 100
    price = 90
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    bid_order_2 = Order(OrderSide.BUY, quantity, user_id, symbol, price, order_type)

    user_id = uuid4()
    quantity = 100
    price = 90
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    ask_order = Order(OrderSide.SELL, quantity, user_id, symbol, price, order_type)

    amd_order_book = OrderBook("AMD")
    amd_order_book.add_order(bid_order_1)
    amd_order_book.add_order(bid_order_2)
    amd_order_book.add_order(ask_order)

    engine = MatchingEngine(amd_order_book)
    trades = engine.match_limit_order()

    total_expected_trades = 1
    assert len(trades) == total_expected_trades
    assert trades[0].buyer_order_id == bid_order_1.id

    assert ask_order.id not in amd_order_book.orders_by_id
    assert amd_order_book.find_best_ask() is None
    assert len(amd_order_book.sell_levels) == 0
    assert len(amd_order_book.sell_prices) == 0

    assert bid_order_1.id not in amd_order_book.orders_by_id
    assert amd_order_book.find_best_bid() is bid_order_2

    total_expected_buy_orders = 1
    assert len(amd_order_book.buy_levels) == total_expected_buy_orders
    assert len(amd_order_book.buy_prices) == total_expected_buy_orders


def test_multiple_buys_against_single_sell():

    user_id = uuid4()
    quantity = 25
    price = 90
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    bid_order_1 = Order(OrderSide.BUY, quantity, user_id, symbol, price, order_type)

    user_id = uuid4()
    quantity = 25
    price = 90
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    bid_order_2 = Order(OrderSide.BUY, quantity, user_id, symbol, price, order_type)

    user_id = uuid4()
    quantity = 50
    price = 90
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    bid_order_3 = Order(OrderSide.BUY, quantity, user_id, symbol, price, order_type)

    user_id = uuid4()
    quantity = 100
    price = 90
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    ask_order = Order(OrderSide.SELL, quantity, user_id, symbol, price, order_type)

    amd_order_book = OrderBook("AMD")
    amd_order_book.add_order(bid_order_1)
    amd_order_book.add_order(bid_order_2)
    amd_order_book.add_order(bid_order_3)
    amd_order_book.add_order(ask_order)

    engine = MatchingEngine(amd_order_book)
    trades = engine.match_limit_order()

    total_expected_trades = 3
    assert len(trades) == total_expected_trades

    assert bid_order_1.id not in amd_order_book.orders_by_id
    assert bid_order_2.id not in amd_order_book.orders_by_id
    assert bid_order_3.id not in amd_order_book.orders_by_id
    assert amd_order_book.find_best_bid() is None
    assert len(amd_order_book.buy_levels) == 0
    assert len(amd_order_book.buy_prices) == 0

    assert ask_order.id not in amd_order_book.orders_by_id
    assert amd_order_book.find_best_ask() is None
    assert len(amd_order_book.sell_levels) == 0
    assert len(amd_order_book.sell_prices) == 0

    # for trade in trades:
    #     print(trade)


def test_match_empty_order_book():

    amd_order_book = OrderBook("AMD")
    engine = MatchingEngine(amd_order_book)
    trades = engine.match_limit_order()

    assert trades is None


def test_only_bids_no_asks():

    user_id = uuid4()
    quantity = 25
    price = 90
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    bid_order = Order(OrderSide.BUY, quantity, user_id, symbol, price, order_type)

    amd_order_book = OrderBook("AMD")
    amd_order_book.add_order(bid_order)

    engine = MatchingEngine(amd_order_book)
    trades = engine.match_limit_order()

    assert trades is None


def test_only_asks_no_bids():
    user_id = uuid4()
    quantity = 100
    price = 90
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    ask_order = Order(OrderSide.SELL, quantity, user_id, symbol, price, order_type)

    amd_order_book = OrderBook("AMD")
    amd_order_book.add_order(ask_order)

    engine = MatchingEngine(amd_order_book)
    trades = engine.match_limit_order()

    assert trades is None


def test_multiple_trades_one_order_survives():

    user_id = uuid4()
    quantity = 100
    price = 10
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    bid_order = Order(OrderSide.BUY, quantity, user_id, symbol, price, order_type)

    user_id = uuid4()
    quantity = 25
    price = 10
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    ask_order_1 = Order(OrderSide.SELL, quantity, user_id, symbol, price, order_type)

    user_id = uuid4()
    quantity = 25
    price = 5
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    ask_order_2 = Order(OrderSide.SELL, quantity, user_id, symbol, price, order_type)

    amd_order_book = OrderBook("AMD")
    amd_order_book.add_order(bid_order)
    amd_order_book.add_order(ask_order_1)
    amd_order_book.add_order(ask_order_2)

    engine = MatchingEngine(amd_order_book)
    trades = engine.match_limit_order()

    total_expected_trades = 2
    assert len(trades) == total_expected_trades

    assert bid_order.id in amd_order_book.orders_by_id
    assert bid_order is amd_order_book.find_best_bid()
    assert bid_order.price * -1 in amd_order_book.buy_prices  # MAX HEAP (PRICES ARE NEGATIVE)
    assert bid_order.price in amd_order_book.buy_levels
    assert bid_order.status == OrderStatus.PARTIALLY_FILLED
    bid_order_expected_remaining_quantity = 50
    assert bid_order.remaining_quantity == bid_order_expected_remaining_quantity

    assert ask_order_1.id not in amd_order_book.orders_by_id
    assert ask_order_2.id not in amd_order_book.orders_by_id
    assert amd_order_book.find_best_ask() is None
    assert len(amd_order_book.sell_levels) == 0
    assert len(amd_order_book.sell_prices) == 0


def test_trade_applies_correct_price():

    user_id = uuid4()
    quantity = 100
    price = 90
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    bid_order = Order(OrderSide.BUY, quantity, user_id, symbol, price, order_type)

    user_id = uuid4()
    quantity = 100
    price = 10
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    ask_order = Order(OrderSide.SELL, quantity, user_id, symbol, price, order_type)

    amd_order_book = OrderBook("AMD")
    amd_order_book.add_order(bid_order)
    amd_order_book.add_order(ask_order)

    engine = MatchingEngine(amd_order_book)
    trades = engine.match_limit_order()

    assert trades[0].price == ask_order.price
