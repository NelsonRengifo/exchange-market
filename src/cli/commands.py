from decimal import Decimal
from src.models.user import User
from src.models.order import Order
from src.models.order_snapshot import OrderSnapshot
from src.engine.exchange_manager import ExchangeManager
from src.models.trade import Trade
from src.models.enums import OrderSide, OrderType
from src.metrics.request_metrics import RequestMetrics
from uuid import UUID

# REFACTOR: Split viewing orders and returning orders into separate functions


class Commands:

    def __init__(self, exchange_manager: ExchangeManager):

        self.exchange = exchange_manager

    def buy_stock(self, user: User, payload: dict, request_metrics: RequestMetrics) -> list[Trade] | None:

        if payload["price"] is None:
            type = OrderType.MARKET_ORDER
        else:
            type = OrderType.LIMIT_ORDER
            payload["price"] = Decimal(payload["price"])

        return self.exchange.submit_order_request(user, OrderSide.BUY, type, payload["quantity"], payload["price"], payload["symbol"], request_metrics)

    def sell_stock(self, user: User, payload: dict, request_metrics: RequestMetrics) -> list[Trade] | None:

        if payload["price"] is None:
            type = OrderType.MARKET_ORDER
        else:
            type = OrderType.LIMIT_ORDER
            payload["price"] = Decimal(payload["price"])

        return self.exchange.submit_order_request(user, OrderSide.SELL, type, payload["quantity"], payload["price"], payload["symbol"], request_metrics)

    def view_open_orders(self, user: User) -> list[Order]:

        return self.exchange.get_open_orders(user)

    def view_completed_orders(self, user: User) -> list[Order]:

        return self.exchange.get_completed_orders(user)

    def view_trades(self, user: User) -> list[Trade]:

        return self.exchange.get_trades(user)

    def view_order_book(self, symbol: str) -> list[OrderSnapshot]:
        return self.exchange.submit_order_book_request(symbol)

    def cancel_order(self, order_id: UUID) -> None:
        self.exchange.submit_order_deletion(order_id)

    def create_user(self, username: str) -> User:
        return User(username)
