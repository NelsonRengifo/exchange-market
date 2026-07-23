from src.engine.order_book import OrderBook
from src.engine.matching_engine import MatchingEngine
from src.models.order import Order
from src.models.user import User
from src.models.enums import OrderType, OrderSide, OrderStatus
from src.models.trade import Trade
from src.persistence.persistence_manager import PersistenceManager
from src.models.order_snapshot import OrderSnapshot
from src.metrics.metrics import Metrics
from uuid import UUID
from decimal import Decimal

# Refactor: remove use of .get() for obtaining engines. symbols MUST exists if not crash the program

class ExchangeManager:

    def __init__(self, persistence_manager: PersistenceManager, metrics: Metrics):

        self.persistence = persistence_manager
        self.metrics = metrics
        self.engines: dict[str, MatchingEngine] = {
            "AAPL": MatchingEngine(OrderBook("AAPL")),  # Apple
            "MSFT": MatchingEngine(OrderBook("MSFT")),  # Microsoft
            "GOOG": MatchingEngine(OrderBook("GOOG")),  # Google
            "AMZN": MatchingEngine(OrderBook("AMZN")),  # Amazon
            "META": MatchingEngine(OrderBook("META")),  # Meta
            "NVDA": MatchingEngine(OrderBook("NVDA")),  # NVIDIA
            "TSLA": MatchingEngine(OrderBook("TSLA")),  # Tesla
            "AMD":  MatchingEngine(OrderBook("AMD")),   # AMD
            "NFLX": MatchingEngine(OrderBook("NFLX")),  # Netflix
            "INTC": MatchingEngine(OrderBook("INTC")),  # Intel
        }

        self.orders_to_symbol: dict[UUID, str] = {}
        self.orders_to_user: dict[UUID, User] = {}
        self.orders_by_id: dict[UUID, Order] = {}

    def _process_matching_results(self, order: Order, trades: list[Trade]) -> None:

        affected_orders: set[Order] = set()
        
        for trade in trades:
            
            buyer_order = self.orders_by_id[trade.buyer_order_id]
            buyer = self.orders_to_user[trade.buyer_order_id]

            seller_order = self.orders_by_id[trade.seller_order_id] 
            seller = self.orders_to_user[trade.seller_order_id]

            buyer.trades.append(trade)
            seller.trades.append(trade)

            affected_orders.add(buyer_order)
            affected_orders.add(seller_order)

            self.metrics.trades_executed += 1
        
        for order in affected_orders:

            user = self.orders_to_user[order.id]
            self._synchronize_order(user, order)

        for trade in trades:

            self.persistence.persist_trade_execution(trade)


    def _synchronize_order(self, user: User, order: Order) -> None:
        
        if order.order_type == OrderType.LIMIT_ORDER and order.status == OrderStatus.FILLED:
            
            self.orders_to_symbol.pop(order.id)
            self.orders_to_user.pop(order.id)
            self.orders_by_id.pop(order.id)
            self.engines.get(order.symbol).order_book.remove_order(order.id)
            self.metrics.active_orders -= 1

            user.open_orders.remove(order)
            user.completed_orders.append(order)

        elif order.order_type == OrderType.MARKET_ORDER:
            
            self.orders_to_symbol.pop(order.id)
            self.orders_to_user.pop(order.id)
            self.orders_by_id.pop(order.id)
            self.engines.get(order.symbol).order_book.remove_order(order.id)
            self.metrics.active_orders -= 1

            if order.status == OrderStatus.FILLED or order.status == OrderStatus.PARTIALLY_FILLED:
                
                user.open_orders.remove(order)
                user.completed_orders.append(order)
            
            elif order.status == OrderStatus.CANCELLED:
                
                user.open_orders.remove(order)
        
        self.persistence.update_order(order) 
    
    
    def _submit_order(self, user: User, order: Order) -> list[Trade] | None:
        
        self.persistence.insert_new_order(order)

        self.orders_to_symbol[order.id] = order.symbol
        self.orders_to_user[order.id] = user
        self.orders_by_id[order.id] = order
        self.metrics.active_orders += 1
        self.metrics.total_orders += 1
        
        matching_engine = self.engines[order.symbol]

        user.open_orders.append(order)
        
        matching_engine.lock.acquire()

        try:
            if order.order_type == OrderType.LIMIT_ORDER:
                matching_engine.order_book.add_order(order)
                trades = matching_engine.match_limit_order()

            else:
                trades = matching_engine.match_market_order(order)

            if trades:
                self._process_matching_results(order, trades)
                return trades
            else:
                if order.order_type == OrderType.MARKET_ORDER:
                    self._synchronize_order(user, order)
        finally:
            matching_engine.lock.release()

        return None
    
    
    def submit_order_request(self, user: User, side: OrderSide, type: OrderType, quantity: int, price: Decimal | None, symbol: str) -> list[Trade] | None:
    
        order = Order(side, quantity, user.user_id, symbol, price, type)
        return self._submit_order(user, order)
    

        
    def _delete_order(self, order_id: UUID) -> None:

        symbol = self.orders_to_symbol.get(order_id)

        if symbol:
            
            engine = self.engines.get(symbol)

            engine.lock.acquire()

            try:
                engine.order_book.remove_order(order_id)
            finally:
                engine.lock.release()
            
            # Order could of changed from OPEN to FILLED while user sends the request
            # If the order no longer exists, it means it was already deleted by the _synchronize_order method
            # use get() to handle that case
            # remember, user sees a snapshot of their open orders not a live view

            user = self.orders_to_user.get(order_id)
            order = self.orders_by_id.get(order_id)

            if user and order:
                user.open_orders.remove(order)
                self.orders_to_symbol.pop(order_id)
                self.orders_to_user.pop(order_id)
                self.persistence.persist_cancel_order(order_id)
                self.metrics.active_orders -= 1

    def submit_order_deletion(self, order_id: UUID) -> None:

        order = self.orders_by_id.get(order_id)

        if order is not None:
            self._delete_order(order_id)


    def submit_order_book_request(self, symbol: str) -> OrderBook:
        
        engine = self.engines.get(symbol)

        engine.lock.acquire()

        try:
            order_book = engine.order_book
            orders = order_book.orders_by_id.values() # all active orders for that order book
            return [OrderSnapshot(order) for order in orders]
        finally:
            engine.lock.release()


    def get_open_orders(self, user: User) -> list[Order]:
        
        return user.open_orders
        

    def get_completed_orders(self, user: User) -> list[Order]:
        
        return user.completed_orders
        
        
    def get_trades(self, user: User) -> list[Trade]:
        
        return user.trades