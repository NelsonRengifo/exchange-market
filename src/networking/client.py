from src.config.environment_loader import load_environment

load_environment()

import socket
import os
import json
from typing import Literal
from src.config.symbols import VALID_SYMBOLS
from src.cli.enums import MenuOption, LoginMenuOption
from src.cli.exchange_menu import Menu
from src.cli.login_menu import LoginMenu
from src.exceptions.configuration import ServerError

# REFACTOR: 
# 1. handle None prices to avoid showing -> "BUY 55 GOOG @ $None"

# Binary Protocol:
    #1 expected bytes 
    #2 message bytes

class Client:

    def __init__(self):
        self.BUFFER_LIMIT: int = 1024
        self.HOST: str = os.getenv("HOST")
        if self.HOST is None:
            raise ServerError("Host address not found.")
        self.PORT: str = os.getenv("PORT")
        if self.PORT is None:
            raise ServerError("Port number not found.")
        # AF_INET = uses IPv4 address (address formatting)
        # SOCK_STREAM = uses TCP (connection type)
        self.client_socket: socket.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.is_logged_in: bool = False

    def _display_metrics(self, metrics: dict) -> None:
        print("\n------ Exchange Statistics ------ \n")

        for key, value in metrics.items(): # REMOVE the duct tape code...
            if key not in ["exchange_times", "matching_times", "persistence_times", "lock_times", "time_per_request"]:
                print(f"{key}: {value}")

        print("\n---------------------------------")

    def connect_client(self) -> None:
        self.client_socket.connect((self.HOST, int(self.PORT)))

    # send request to server
    def send_request(self, request: dict) -> None:
        data = json.dumps(request)
        header = len(data)
        self.client_socket.sendall(header.to_bytes(4, "big", signed=False)) # let server know size of payload
        self.client_socket.sendall(data.encode("utf-8")) # send ACTUAL payload


    # the response of the engine via server
    def get_server_response(self) -> dict:
        header = self.client_socket.recv(4) # expected response size
        expected_bytes: int = int.from_bytes(header, "big", signed=False) # 4 bytes used here for unsigned int
        received_bytes: int = 0
        buffer: bytearray = bytearray() # store chunks of the message here
        while received_bytes < expected_bytes:
            chunk = self.client_socket.recv(self.BUFFER_LIMIT)
            received_bytes += len(chunk) # remember: bytes is a byte object represented as b"..." -> [104, 108, 101, ...] ASCII
            buffer.extend(chunk)
        
        return json.loads(buffer)

    def build_order_request(self, order_side: Literal["buy", "sell"]) -> dict:
        print("\n===== Available Symbols =====")
        for symbol in VALID_SYMBOLS:
            print(symbol)

        symbol = input("\nSymbol: ").upper()

        price = input("Price: ")
        if price == "":
            price = None

        quantity = int(input("Quantity: "))

        return {"command": order_side, "symbol": symbol, "price": price, "quantity": quantity}

    def run(self) -> None:
        self.connect_client()
        while True:
            if not self.is_logged_in:
                login_menu = LoginMenu()
                login_menu.display_menu()
                option = login_menu.get_selection()

                match option:
                    case LoginMenuOption.LOGIN:
                        user_input = input("enter username: ").strip().lower()
                        request = {"command": "login", "username": user_input}
                        self.send_request(request)
                        response = self.get_server_response()
                        if response["status"] == "success":
                            self.is_logged_in = True
                        else:
                            print("\nuser not found")
                    case LoginMenuOption.REGISTER:
                        username = input("Enter name: ").strip().lower()
                        self.send_request({"command": "register", "username": username})
                        response = self.get_server_response()
                        if response["status"] == "success":
                            print("\nAccount Created")
                            self.is_logged_in = True
                        else:
                            print("\nFailed to create account")
                    case LoginMenuOption.GET_METRICS:
                        self.send_request({"command": "get metrics"})
                        response = self.get_server_response()
                        if response["status"] == "success":
                            self._display_metrics(response["data"])
                        else:
                            print("\nUnable to obtain exchange metrics")
                    case LoginMenuOption.EXIT:
                        request = {"command": "exit"}
                        self.send_request(request)
                        response = self.get_server_response()
                        if response["status"] == "success":
                            print("\nClosing app...")
                            break
                        else:
                            print("\nError: failed to close application")

            else:  # Exchange Menu
                main_menu = Menu()
                main_menu.display_menu()
                option = main_menu.get_selection()

                match option:
                    case MenuOption.BUY_STOCK:
                        request = self.build_order_request("buy")
                        self.send_request(request)
                        response = self.get_server_response()
                        if response["status"] == "success":
                            print("\n<-Order placed->")
                        else:
                            print("\nerror: could not place order")
                    case MenuOption.SELL_STOCK:
                        request = self.build_order_request("sell")
                        self.send_request(request)
                        response = self.get_server_response()
                        if response["status"] == "success":
                            print("\n<-Order placed->")
                        else:
                            print("\nerror: could not place order")
                    case MenuOption.VIEW_OPEN_ORDERS:
                        request = {"command": "view open orders"}
                        self.send_request(request)
                        response = self.get_server_response()
                        if response["status"] == "success" and response["data"] is not None:
                            orders: list[dict] = response["data"]
                            for index, order in enumerate(orders, 1):
                                print(f"\n{index}. {order["side"]} {order["original_quantity"]} {order["symbol"]} @ ${order["price"]}")
                        else:
                            print("\nNo orders found")
                    case MenuOption.VIEW_COMPLETED_ORDERS:
                        request = {"command": "view completed orders"}
                        self.send_request(request)
                        response = self.get_server_response()
                        if response["status"] == "success" and response["data"] is not None:
                            orders: list[dict] = response["data"]
                            for index, order in enumerate(orders, 1):
                                if order["price"] is not None:
                                    print(f"\n{index}. {order["side"]} {order["original_quantity"]} {order["symbol"]} @ ${order["price"]}")
                                else:
                                    print(f"\n{index}. {order["side"]} {order["original_quantity"]} {order["symbol"]}")
                        else:
                            print("\nNo orders found")
                    case MenuOption.VIEW_TRADE_HISTORY:
                        request = {"command": "view trade history"}
                        self.send_request(request)
                        response = self.get_server_response()
                        if response["status"] == "success" and response["data"] is not None:
                            trades: list[dict] = response["data"]
                            for index, trade in enumerate(trades, 1):
                                print(f"\n{index}. {trade["symbol"]} {trade["quantity"]} @ ${trade["price"]}")
                        else:
                            print("\nNo trades found")
                    case MenuOption.VIEW_ORDER_BOOK:
                        print("\n===== Available Symbols =====")
                        for symbol in VALID_SYMBOLS:
                            print(symbol)
                        symbol = input("\nSymbol: ").upper()
                        self.send_request({"command": "view order book", "symbol": symbol})
                        response = self.get_server_response()
                        if response["status"] == "success" and response["data"] is not None:
                            orders = response["data"]
                            if len(orders) > 0:
                                print(f"\n====== {symbol} ======")
                                print("\nBUY ORDERS\n")

                                for index, order in enumerate(orders, 1): # Refactor: EXTREMELY RARE but a market order could be returned
                                    if order["side"] == "BUY" and order["status"] != "FILLED":
                                        print(f"{index}. {order["remaining_quantity"]} SH @ ${order["price"]}")

                                print("\nSELL ORDERS\n")

                                for index, order in enumerate(orders, 1):
                                    if order["side"] == "SELL" and order["status"] != "FILLED":
                                        print(f"{index}. {order["remaining_quantity"]} SH @ ${order["price"]}")
                        else:
                            print(f"No orders are available for {symbol}")
                    case MenuOption.CANCEL_ORDER:
                        self.send_request({"command": "view open orders"})
                        response = self.get_server_response()
                        if response["status"] == "success" and response["data"] is not None:
                            orders = response["data"]
                            order_mapping = {}
                            if not orders:
                                print("\nNo orders available")
                        else:
                            for index, order in enumerate(orders, 1):
                                print(f"\n{index}. {order["side"]} {order["original_quantity"]} {order["symbol"]} @ ${order["price"]}")    
                                order_mapping[index] = order
                            
                            print("\n0. Return")
                            selection = int(input("\n> "))
                            while selection < 0 or selection > len(orders):
                                print("\nInvalid option... try again (enter 0 to return)")
                                selection = int(input("\n> "))
                            if selection == 0:
                                break
                            order_to_delete = order_mapping[selection]
                            self.send_request({"command": "cancel order", "order_id": order_to_delete["order_id"]})
                            response = self.get_server_response()

                            if response["status"] == "success":
                                print("\nOrder deleted")
                            else:
                                print("\nError: could not delete order")
                    case MenuOption.LOGOUT:
                        request = {"command": "logout"}
                        self.send_request(request)
                        response = self.get_server_response()
                        if response["status"] == "success":
                                print("\nGoodbye!")
                                self.is_logged_in = False
                        else:
                            print("\nError: failed to logout")



if __name__ == "__main__":
    client = Client()
    client.run()
