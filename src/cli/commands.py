from decimal import Decimal
from src.models.user import User
from src.models.order import Order
from src.engine.exchange_manager import ExchangeManager
from src.models.trade import Trade
from src.models.enums import OrderSide, OrderType, OrderStatus
from src.config.symbols import VALID_SYMBOLS

# REFACTOR: Split viewing orders and returning orders into separate functions

class Commands:

    def __init__(self, exchange_manager: ExchangeManager):

        self.exchange = exchange_manager

    def _display_available_symbols(self) -> None:

        print("\n===== Available Symbols =====")

        for symbol in VALID_SYMBOLS:
            print(symbol)

    def buy_stock(self, user: User) -> list[Trade] | None:
        
        self._display_available_symbols()
        symbol = input("\nSymbol: ").upper()

        price = input("Price: ")
        if price == "":
            price = None

        quantity = int(input("Quantity: "))

        if price is None:
            type = OrderType.MARKET_ORDER
        else:
            type = OrderType.LIMIT_ORDER
            price = Decimal(price)

        return self.exchange.submit_order_request(user, OrderSide.BUY, type, quantity, price, symbol)

    def sell_stock(self, user: User) -> list[Trade] | None:
        
        self._display_available_symbols()
        symbol = input("\nSymbol: ").upper()

        price = input("Price: ")
        if price == "":
            price = None

        quantity = int(input("Quantity: "))

        if price is None:
            type = OrderType.MARKET_ORDER
        else:
            type = OrderType.LIMIT_ORDER
            price = Decimal(price)

        return self.exchange.submit_order_request(user, OrderSide.SELL, type, quantity, price, symbol)

    def view_open_orders(self, user: User) -> list[Order]:
        
        orders = self.exchange.get_open_orders(user)

        for i in range(len(orders)):
            order = orders[i]
            print(f"{i + 1}. {order.side.value} {order.remaining_quantity} {order.symbol} @ ${order.price}")
        
        return orders

    def view_completed_orders(self, user: User) -> list[Order]:
        
        orders = self.exchange.get_completed_orders(user)
        
        for i in range(len(orders)):
            order = orders[i]
            print(f"{i + 1}. {order.side.value} {order.original_quantity} {order.symbol} @ ${order.price}")
        
        return orders

    def view_trades(self, user: User) -> list[Trade]:
        
        trades = self.exchange.get_trades(user)

        for i in range(len(trades)):
            trade = trades[i]
            print(f"{i + 1}. {trade.symbol} {trade.quantity} @ ${trade.price}")

        return trades
        

    def view_order_book(self) -> None:

        self._display_available_symbols()
        symbol: str = input("\nSymbol: ").strip().upper()

        order_book = self.exchange.submit_order_book_request(symbol)

        print(f"\n====== {symbol} ======")
        print("\nBUY ORDERS\n")

        for number, order in enumerate(order_book.orders_by_id.values(), 1):
            if order.side == OrderSide.BUY and order.status != OrderStatus.FILLED:
                print(f"{number}. {order.remaining_quantity} SH @ ${order.price}")

        print("\nSELL ORDERS\n")

        for number, order in enumerate(order_book.orders_by_id.values(), 1):
            if order.side == OrderSide.SELL and order.status != OrderStatus.FILLED:
                print(f"{number}. {order.remaining_quantity} SH @ ${order.price}")


    def cancel_order(self, user: User) -> None:
        
        orders = self.view_open_orders(user)
        if not orders:
            print("\nNo orders available")
            return
        
        print("\n0. Return")
        
        selection = int(input("\n> "))

        while selection < 0 or selection > len(orders):
            print("\nInvalid option... try again (enter 0 to return)")
            selection = int(input("\n> "))

        if selection == 0:
            return
        
        order_to_delete = orders[selection - 1] # -1 to make it 0-indexed

        self.exchange.submit_order_deletion(order_to_delete.id)

    
    def get_user_name(self) -> str:
        
        return input("Enter name: ").strip().lower()
    
    def create_user(self) -> User:

        name = self.get_user_name()
        return User(name)
        
