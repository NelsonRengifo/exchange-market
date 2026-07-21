from src.engine.order_book import OrderBook
from src.models.trade import Trade
from src.models.enums import OrderStatus, OrderSide
from src.models.order import Order
from threading import Lock


class MatchingEngine:

    def __init__(self, order_book: OrderBook) -> None:
        self.order_book = order_book
        self.lock = Lock()

    def match_limit_order(self) -> list[Trade] | None:

        trade_list: list[Trade] = []
        best_bid_order = self.order_book.find_best_bid()
        best_ask_order = self.order_book.find_best_ask()

        while (best_bid_order and best_ask_order) and (best_bid_order.price >= best_ask_order.price):

            shares_traded = min(best_ask_order.remaining_quantity, best_bid_order.remaining_quantity)
            trade = Trade(self.order_book.symbol, best_bid_order.id, best_ask_order.id, shares_traded, best_ask_order.price)

            # Update best_bid_order
            best_bid_order.remaining_quantity -= shares_traded

            if best_bid_order.remaining_quantity > 0:
                best_bid_order.status = OrderStatus.PARTIALLY_FILLED
            else:
                best_bid_order.status = OrderStatus.FILLED
                self.order_book.remove_order(best_bid_order.id)

            # Update best_ask_order
            best_ask_order.remaining_quantity -= shares_traded

            if best_ask_order.remaining_quantity > 0:
                best_ask_order.status = OrderStatus.PARTIALLY_FILLED
            else:
                best_ask_order.status = OrderStatus.FILLED
                self.order_book.remove_order(best_ask_order.id)

            trade_list.append(trade)

            best_bid_order = self.order_book.find_best_bid()
            best_ask_order = self.order_book.find_best_ask()

        return trade_list if trade_list else None

    def match_market_order(self, order: Order) -> list[Trade] | None:

        trade_list: list[Trade] = []
        
        if order.side == OrderSide.BUY:
            get_resting_order = self.order_book.find_best_ask
        else:
            get_resting_order = self.order_book.find_best_bid

        while order.remaining_quantity > 0:

            resting_order = get_resting_order()

            if resting_order is None:   
                break

            if order.side == OrderSide.BUY:
                buyer_order_id = order.id
                seller_order_id = resting_order.id
            else:
                buyer_order_id = resting_order.id
                seller_order_id = order.id

            shares_traded = min(order.remaining_quantity, resting_order.remaining_quantity)

            trade = Trade(self.order_book.symbol, buyer_order_id, seller_order_id, shares_traded, resting_order.price)

            # Update market order quantity
            order.remaining_quantity -= shares_traded

            # Update resting order
            resting_order.remaining_quantity -= shares_traded

            if resting_order.remaining_quantity > 0:
                resting_order.status = OrderStatus.PARTIALLY_FILLED
            else:
                resting_order.status = OrderStatus.FILLED
                self.order_book.remove_order(resting_order.id)

            trade_list.append(trade)

        if order.remaining_quantity == order.original_quantity:
            order.status = OrderStatus.CANCELLED

        elif order.remaining_quantity > 0:
            order.status = OrderStatus.PARTIALLY_FILLED

        else:
            order.status = OrderStatus.FILLED

        return trade_list if trade_list else None
