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
# 7. Replace print() debugging with the logging module.
# 
# 8. Handle closing the server gracefully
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
from src.networking.session import Session
from src.metrics.metrics import Metrics
from uuid import UUID
from src.metrics.request_metrics import RequestMetrics
from time import time
import threading
import traceback


class Application:

    def __init__(self):

        self.db = get_db()
        self.metrics = Metrics()
        self.persistence_manager = PersistenceManager(self.db, self.metrics)
        self.exchange = ExchangeManager(self.persistence_manager, self.metrics)
        self.exchange_menu = Menu()
        self.login_menu = LoginMenu()
        self.commands = Commands(self.exchange)
        self.users_by_username: dict[str, User] = {}
        self.load_market: ExchangeLoader = ExchangeLoader()
        self.server = Server()

    def run(self) -> None:
        users = self.load_market.load_market(self.db, self.exchange)

        for user in users:
            self.users_by_username[user.name] = user

        self.server.start_server()
        
        while True:
            communication_socket, client_address = self.server.accept_client()
            self.metrics.connected_clients += 1
            t = threading.Thread(target=self.handle_client, args=(Session(communication_socket, client_address),))
            t.start()
    
    def handle_client(self, session: Session) -> None:
        while True:
            t = threading.current_thread()
            t.name = session.client_address[0] + f":{str(session.client_address[1])}"
            request_data = session.receive_request() # if client disconnected, TCP sends b'' to let you know
            start = time()
            if not request_data:
                break # means we got b'' so end this thread (client disconnected)
            command = request_data["command"]
            # local container for the thread
            request_metrics = RequestMetrics()

            if session.user is not None:
                match command:
                    case CommandOption.BUY_STOCK.value:
                        try:
                            self.commands.buy_stock(session.user, request_data, request_metrics)
                            session.send_response({"status": "success"})
                            end = time()
                            self.metrics.time_per_request.append((end - start) * 1000)
                        except Exception:
                            traceback.print_exc()
                            session.send_response({"status": "error"})
                    case CommandOption.SELL_STOCK.value:
                        try:
                            self.commands.sell_stock(session.user, request_data, request_metrics)
                            session.send_response({"status": "success"})
                            end = time()
                            self.metrics.time_per_request.append((end - start) * 1000)
                        except Exception:
                            traceback.print_exc()
                            session.send_response({"status": "error"})
                    case CommandOption.VIEW_OPEN_ORDERS.value:
                        orders = serialize_orders(self.commands.view_open_orders(session.user))
                        session.send_response({"status": "success", "data": orders})
                    case CommandOption.VIEW_COMPLETED_ORDERS.value:
                        orders = serialize_orders(self.commands.view_completed_orders(session.user))
                        session.send_response({"status": "success", "data": orders})
                    case CommandOption.VIEW_TRADE_HISTORY.value:
                        trades = serialize_trades(self.commands.view_trades(session.user))
                        session.send_response({"status": "success", "data": trades})
                    case CommandOption.VIEW_ORDER_BOOK.value: # Refactor: avoid sending FILLED orders
                        orders = self.commands.view_order_book(request_data["symbol"])
                        orders = serialize_orders(orders)
                        session.send_response({"status": "success", "data": orders})
                    case CommandOption.CANCEL_ORDER.value:
                        order_id = request_data["order_id"]
                        try:
                            self.commands.cancel_order(UUID(order_id))
                            session.send_response({"status": "success"})
                        except Exception:
                            session.send_response({"status": "error"})
                            raise
                    case CommandOption.LOGOUT.value:
                        session.user = None
                        session.send_response({"status": "success"})
            else:
                match command:
                    case CommandOption.LOGIN.value:
                        session.user = self.users_by_username.get(request_data["username"])
                        if session.user:
                            session.send_response({"status": "success"})
                            t.name+= f"-{session.user.name}"
                        else:
                            session.send_response({"status": "error"})
                    case CommandOption.REGISTER.value:
                        try:
                            user = self.commands.create_user(request_data["username"])
                            self.persistence_manager.persist_new_user(user)
                            session.send_response({"status": "success"})
                        except Exception as e:
                            print(e)
                            session.send_response({"status": "error"})
                        session.user = user
                        t.name+= f"-{session.user.name}"
                        self.users_by_username[user.name] = user
                    case CommandOption.GET_METRICS.value:
                        session.send_response({"status": "success", "data": self.metrics.get_report_data()})
                    case CommandOption.EXIT.value:
                        session.send_response({"status": "success"})
                        # print(f"{threading.current_thread().name}: EXIT received")
                        session.close_client()
                        self.metrics.connected_clients -= 1
                        break
                    

if __name__ == "__main__":

    app = Application()
    app.run()
