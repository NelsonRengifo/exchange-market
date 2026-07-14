# ============================================================================
# FUTURE REFACTOR NOTES
#
# 1. Introduce a RequestDispatcher (or CommandDispatcher).
#    - Move the large `match command` block out of Application.
#    - Application should only coordinate the server lifecycle.
#
# 2. Standardize all responses.
#    - Always return:
#        {
#            "status": "SUCCESS" | "ERROR",
#            "data": ...,
#            "message": ...
#        }
#
# 3. Replace generic `except Exception` with domain-specific exceptions.
#
# 4. Create a client helper:
#        response = client.request(payload)
#    instead of repeating:
#        send_request(...)
#        get_server_response()
#
# 5. Introduce request models instead of raw dictionaries.
#    Example:
#        LoginRequest
#        BuyOrderRequest
#        SellOrderRequest
#
# 6. Keep serializers isolated from the domain.
#    Domain objects should never know about JSON.
#
# 7. Implement proper TCP message framing.
#    Use newline-delimited JSON instead of assuming recv() receives
#    an entire message.
#
# 8. Replace print() debugging with the logging module.
#
# 9. Consider introducing a Session object once multiple clients are
#    supported instead of storing Application.user.
# ============================================================================

from src.config.environment_loader import load_environment

load_environment()

from src.persistence.exchange_loader import ExchangeLoader
from src.models.user import User
from src.cli.enums import CommandOption
from src.cli.commands import Commands
from src.cli.login_menu import LoginMenu
from src.cli.exchange_menu import Menu
from src.persistence.persistence_manager import PersistenceManager
from src.engine.exchange_manager import ExchangeManager
from src.persistence.connection import get_db
from src.networking.server import Server
from src.networking.serializer import serialize_orders, serialize_trades
from uuid import UUID


class Application:

    def __init__(self):

        self.db = get_db()
        self.persistence_manager = PersistenceManager(self.db)
        self.exchange = ExchangeManager(self.persistence_manager)
        self.exchange_menu = Menu()
        self.login_menu = LoginMenu()
        self.commands = Commands(self.exchange)
        self.users_by_username: dict[str, User] = {}
        self.user: User | None = None
        self.load_market: ExchangeLoader = ExchangeLoader()
        self.server = Server()

    def run(self):

        users = self.load_market.load_market(self.db, self.exchange)

        for user in users:
            self.users_by_username[user.name] = user

        self.server.start_server()

        while True:
            self.server.accept_client()

            while True:
                request_data = self.server.receive_request()
                command = request_data["command"]

                if self.user is not None:
                    match command:
                        case CommandOption.BUY_STOCK.value:
                            try:
                                self.commands.buy_stock(self.user, request_data)
                                self.server.send_response({"status": "success"})
                            except Exception:
                                self.server.send_response({"status": "error"})

                        case CommandOption.SELL_STOCK.value:
                            try:
                                self.commands.sell_stock(self.user, request_data)
                                self.server.send_response({"status": "success"})
                            except Exception:
                                self.server.send_response({"status": "error"})

                        case CommandOption.VIEW_OPEN_ORDERS.value:
                            orders = serialize_orders(self.commands.view_open_orders(self.user))
                            self.server.send_response({"status": "success", "data": orders})

                        case CommandOption.VIEW_COMPLETED_ORDERS.value:
                            orders = serialize_orders(self.commands.view_completed_orders(self.user))
                            self.server.send_response({"status": "success", "data": orders})

                        case CommandOption.VIEW_TRADE_HISTORY.value:
                            trades = serialize_trades(self.commands.view_trades(self.user))
                            self.server.send_response({"status": "success", "data": trades})

                        case CommandOption.VIEW_ORDER_BOOK.value: # Refactor: avoid sending FILLED orders
                            order_book = self.commands.view_order_book(request_data["symbol"])
                            order_objects = order_book.orders_by_id.values() # all active orders for that order book
                            orders = serialize_orders(order_objects)
                            self.server.send_response({"status": "success", "data": orders})

                        case CommandOption.CANCEL_ORDER.value:
                            order_id = request_data["order_id"]
                            try:
                                self.commands.cancel_order(UUID(order_id))
                                self.server.send_response({"status": "success"})
                            except Exception as e:
                                print(e)
                                self.server.send_response({"status": "error"})

                        case CommandOption.LOGOUT.value:
                            self.user = None
                else:
                    match command:
                        case CommandOption.LOGIN.value:
                            self.user = self.users_by_username.get(request_data["username"])
                            if self.user:
                                self.server.send_response({"status": "success"})
                            else:
                                self.server.send_response({"status": "error"})

                        case CommandOption.REGISTER.value:
                            try:
                                user = self.commands.create_user(request_data["username"])
                                self.persistence_manager.persist_new_user(user)
                                self.server.send_response({"status": "success"})
                            except Exception as e:
                                print(e)
                                self.server.send_response({"status": "error"})
                            self.user = user
                            self.users_by_username[user.name] = user
                        
                        case CommandOption.EXIT.value:
                            break
            self.server.close_server()
            self.db.close()
            break


if __name__ == "__main__":

    app = Application()
    app.run()
