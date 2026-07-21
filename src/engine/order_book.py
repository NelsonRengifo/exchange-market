from src.models.order import Order
from collections import defaultdict
from collections import deque
from uuid import UUID
from heapq import heappush, heappop
from src.models.enums import OrderSide


class OrderBook:

    def __init__(self, symbol: str) -> None:

        self.symbol = symbol

        # HASH MAPS
        self.buy_levels: dict[int, Order] = defaultdict(deque)
        self.sell_levels: dict[int, Order] = defaultdict(deque)
        self.orders_by_id: dict[UUID, Order] = {}

        # MAX HEAP (use negative values)
        self.buy_prices: list[int] = []

        # MIN HEAP
        self.sell_prices: list[int] = []

    def add_order(self, order: Order) -> None:

        if order.side == OrderSide.BUY:
            level = self.buy_levels
            heap = self.buy_prices
            heap_price = order.price * -1
        else:
            level = self.sell_levels
            heap = self.sell_prices
            heap_price = order.price

        if order.price not in level:
            heappush(heap, heap_price)

        level[order.price].append(order)
        self.orders_by_id[order.id] = order

    def remove_order(self, order_id: UUID) -> None:

        order = self.orders_by_id.get(order_id)

        if order:
            self.orders_by_id.pop(order_id)
        else:
            return

        if order.side == OrderSide.BUY:
            level = self.buy_levels
        else:
            level = self.sell_levels

        level[order.price].remove(order)

        if not level[order.price]:  # Meaning, the price has no orders attached to it
            level.pop(order.price)  # so remove it as a key

    def find_best_bid(self) -> Order | None:
        # Lazy Deletion
        while self.buy_prices:
            price = self.buy_prices[0] * -1

            if price in self.buy_levels:
                return self.buy_levels[price][0] # get order at that price that came first

            heappop(self.buy_prices) # the dict has no orders at that price (it was deleted so remove it from the heap as well)

        return None

    def find_best_ask(self) -> Order | None:
        # Lazy Deletion
        while self.sell_prices:

            price = self.sell_prices[0]

            if price in self.sell_levels:
                return self.sell_levels[price][0] # get order at that price that came first

            heappop(self.sell_prices) # the dict has no orders at that price (it was deleted so remove it from the heap as well)

        return None
