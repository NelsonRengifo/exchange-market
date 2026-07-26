from src.engine.order_book import OrderBook
from src.engine.matching_engine import MatchingEngine
from src.models.order import Order
from src.models.user import User
from src.models.enums import OrderType, OrderSide, OrderStatus
from src.models.trade import Trade
from src.persistence.persistence_manager import PersistenceManager
from src.models.order_snapshot import OrderSnapshot
from src.metrics.metrics import Metrics
from src.metrics.request_metrics import RequestMetrics
from uuid import UUID
from decimal import Decimal
from time import time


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

    def _process_matching_results(self, order: Order, trades: list[Trade], request_metrics: RequestMetrics) -> None:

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
            self._synchronize_order(user, order, request_metrics)

        start = time()
        for trade in trades:
            self.persistence.persist_trade_execution(trade)
        end = time()
        request_metrics.persistence_time += end - start

    def _synchronize_order(self, user: User, order: Order, request_metrics: RequestMetrics) -> None:
        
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

        start = time()
        self.persistence.update_order(order)
        end = time()
        request_metrics.persistence_time += end - start

    
    def _submit_order(self, user: User, order: Order, request_metrics: RequestMetrics) -> list[Trade] | None:

        exchange_start = time()

        start = time()
        self.persistence.insert_new_order(order)
        end = time()

        request_metrics.persistence_time += end - start

        self.orders_to_symbol[order.id] = order.symbol
        self.orders_to_user[order.id] = user
        self.orders_by_id[order.id] = order
        self.metrics.active_orders += 1
        self.metrics.total_orders += 1
        
        matching_engine = self.engines[order.symbol]

        user.open_orders.append(order)

        # Determine how long a thread waits for the lock
        lock_start = time()
        matching_engine.lock.acquire()
        lock_end = time()

        matching_total = 0

        try:
            if order.order_type == OrderType.LIMIT_ORDER:
                matching_engine.order_book.add_order(order)
                # MATCHING SEGMENT
                matching_start= time()
                trades = matching_engine.match_limit_order() 
                matching_end = time()
                matching_total = matching_end - matching_start

            else:
                 # MATCHING SEGMENT
                matching_start = time()
                trades = matching_engine.match_market_order(order)
                matching_end = time()
                matching_total = matching_end - matching_start
            if trades:
                self._process_matching_results(order, trades, request_metrics)
    
            else:
                if order.order_type == OrderType.MARKET_ORDER:
                    self._synchronize_order(user, order, request_metrics)
        finally:
            matching_engine.lock.release()

        exchange_end = time()

        lock_total = lock_end - lock_start

        # print(f"Exchange total: {(exchange_end - exchange_start) * 1000} ms")
        # print(f"Lock total: {lock_total * 1000} ms")
        # print(f"Matching total: {matching_total * 1000} ms")
        # print(f"Persistence total: {request_metrics.persistence_time * 1000} ms")

        # Determine how much time was spent on ExchangeManager only
        exchange_total = (exchange_end - exchange_start) - (lock_total + matching_total + request_metrics.persistence_time)

        # convert to milliseconds
        lock_total *= 1000
        exchange_total *= 1000
        matching_total *= 1000
        request_metrics.persistence_time *= 1000

        request_metrics.lock_time = lock_total
        request_metrics.exchange_time = exchange_total
        request_metrics.matching_time = matching_total

        # print(f"Lock time: {request_metrics.lock_time}")
        # print(f"Exchange time: {request_metrics.exchange_time}")
        # print(f"Matching time: {request_metrics.matching_time}")
        # print(f"Persistence time: {request_metrics.persistence_time}")

        # assert request_metrics.lock_time > 0
        # assert request_metrics.exchange_time > 0
        # assert request_metrics.matching_time > 0
        # assert request_metrics.persistence_time > 0

        self.metrics.lock_times.append(request_metrics.lock_time) 
        self.metrics.exchange_times.append(request_metrics.exchange_time) 
        self.metrics.matching_times.append(request_metrics.matching_time)
        self.metrics.persistence_times.append(request_metrics.persistence_time)

        # assert len(self.metrics.lock_times) > 0
        # assert len(self.metrics.exchange_times) > 0
        # assert len(self.metrics.matching_times) > 0
        # assert len(self.metrics.persistence_times) > 0

        return trades if trades else None
    
    
    def submit_order_request(self, 
                             user: User, 
                             side: OrderSide, 
                             type: OrderType, 
                             quantity: int, 
                             price: Decimal | None, 
                             symbol: str,
                             request_metrics: RequestMetrics) -> list[Trade] | None:
    
        order = Order(side, quantity, user.user_id, symbol, price, type)
        return self._submit_order(user, order, request_metrics)
    

        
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