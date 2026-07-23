from src.cli.enums import MenuOption
from src.cli.exchange_menu import Menu


def test_buy_stock_option_is_returned():

    menu = Menu()

    # INPUT: 1
    assert menu.get_selection() == MenuOption.BUY_STOCK


def test_sell_stock_option_is_returned():

    menu = Menu()

    # INPUT: 2
    assert menu.get_selection() == MenuOption.SELL_STOCK


def test_view_open_orders_is_returned():

    menu = Menu()

    # INPUT: 3
    assert menu.get_selection() == MenuOption.VIEW_OPEN_ORDERS


def test_view_completed_orders_is_returned():

    menu = Menu()

    # INPUT: 4
    assert menu.get_selection() == MenuOption.VIEW_COMPLETED_ORDERS


def test_view_trade_orders_is_returned():

    menu = Menu()

    # INPUT: 5
    assert menu.get_selection() == MenuOption.VIEW_TRADE_HISTORY


def test_view_orderbook_is_returned():

    menu = Menu()

    # INPUT: 6
    assert menu.get_selection() == MenuOption.VIEW_ORDER_BOOK


def test_cancel_order():

    menu = Menu()

    # INPUT: 7
    assert menu.get_selection() == MenuOption.CANCEL_ORDER


def test_logout():

    menu = Menu()

    # INPUT: 8
    assert menu.get_selection() == MenuOption.LOGOUT
