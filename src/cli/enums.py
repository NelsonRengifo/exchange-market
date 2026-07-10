from enum import Enum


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
    EXIT = 3
