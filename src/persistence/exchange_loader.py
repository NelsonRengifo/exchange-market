from src.models.user import User
from src.persistence.repositories.user_repository import get_users

from src.models.order import Order
from src.models.enums import (OrderStatus, OrderType)
from src.persistence.repositories.order_repository import get_orders

from src.models.trade import Trade
from src.persistence.repositories.trade_repository import get_trades

from src.engine.exchange_manager import ExchangeManager

from psycopg import Connection
from uuid import UUID

class ExchangeLoader:

    def load_market(self, db: Connection, exchange: ExchangeManager) -> list[User]:

        users:  list[User]  = get_users(db)
        orders: list[Order] = get_orders(db)
        trades: list[Trade] = get_trades(db)   
        
        user_map: dict[UUID, User] = {user.user_id: user for user in users} # user UUID -> User
        order_map: dict[UUID, User] = {} # order UUID -> User

        for order in orders:

            user = user_map[order.user_id]

            order_map[order.id] = user

            if order.status == OrderStatus.OPEN or order.status == OrderStatus.PARTIALLY_FILLED:

                user.open_orders.append(order)

                if order.order_type == OrderType.LIMIT_ORDER:

                    exchange.orders_to_symbol[order.id] = order.symbol
                    exchange.orders_to_user[order.id] = user
                    exchange.orders_by_id[order.id] = order

                    order_book = exchange.engines[order.symbol].order_book

                    order_book.add_order(order)
            
            else:

                user.completed_orders.append(order)


        for trade in trades:

            buyer_user = order_map[trade.buyer_order_id]
            seller_user = order_map[trade.seller_order_id]

            buyer_user.trades.append(trade)
            seller_user.trades.append(trade)
        
        return users