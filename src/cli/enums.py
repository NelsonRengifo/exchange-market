from enum import Enum

# Client menu
class MenuOption(Enum):
    BUY_STOCK = 1
    SELL_STOCK = 2
    VIEW_OPEN_ORDERS = 3
    VIEW_COMPLETED_ORDERS = 4
    VIEW_TRADE_HISTORY = 5
    VIEW_ORDER_BOOK = 6
    CANCEL_ORDER = 7
    LOGOUT = 8


class LoginMenuOption(Enum):
    LOGIN = 1
    REGISTER = 2
    GET_METRICS = 3
    EXIT = 4

# Internal menu
class CommandOption(Enum):
    LOGIN = "login"
    REGISTER = "register"
    EXIT = "exit"
    GET_METRICS = "get metrics"
    BUY_STOCK = "buy"
    SELL_STOCK = "sell"
    VIEW_OPEN_ORDERS = "view open orders"
    VIEW_COMPLETED_ORDERS = "view completed orders"
    VIEW_TRADE_HISTORY = "view trade history"
    VIEW_ORDER_BOOK = "view order book"
    CANCEL_ORDER = "cancel order"
    LOGOUT = "logout"
