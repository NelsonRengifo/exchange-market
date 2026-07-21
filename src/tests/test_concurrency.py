from src.networking.client import Client
from src.models.enums import OrderType, OrderSide
from src.config.symbols import VALID_SYMBOLS
from src.config.bot_names import BOT_NAMES
from src.cli.enums import MenuOption
from typing import Callable, Literal
import threading
import random

# BOT_NAMES: list[str] = [
#     "adam",
#     "eve",
#     "noah",
#     "abraham",
#     "sarah",
#     "isaac",
#     "rebekah",
#     "jacob",
#     "esau",
#     "joseph",
#     "moses",
#     "aaron",
#     "miriam",
#     "joshua",
#     "samuel",
#     "david",
#     "solomon",
#     "elijah",
#     "elisha",
#     "isaiah",
#     "jeremiah",
#     "ezekiel",
#     "daniel",
#     "jonah",
#     "esther",
#     "ruth",
#     "mary",
#     "barnabas",
#     "peter",
#     "paul",
#     "abel",
#     "seth",
#     "enoch",
#     "methuselah",
#     "lamech",
#     "shem",
#     "ham",
#     "japheth",
#     "lot",
#     "melchizedek",
#     "hagar",
#     "ishmael",
#     "zipporah",
#     "phinehas",
#     "caleb",
#     "gideon",
#     "deborah",
#     "barak",
#     "samson",
#     "delilah",
#     "boaz",
#     "naomi",
#     "eli",
#     "saul",
#     "jonathan",
#     "nathan",
#     "gad",
#     "asa",
#     "jehoshaphat",
#     "hezekiah",
#     "josiah",
#     "nehemiah",
#     "ezra",
#     "job",
#     "joel",
#     "amos",
#     "obadiah",
#     "micah",
#     "nahum",
#     "habakkuk",
#     "zephaniah",
#     "haggai",
#     "zechariah",
#     "malachi",
#     "matthew",
#     "mark",
#     "luke",
#     "john",
#     "andrew",
#     "philip",
#     "thomas",
#     "bartholomew",
#     "james",
#     "jude",
#     "timothy",
#     "titus",
#     "silas",
#     "apollos",
#     "aquila",
#     "priscilla",
#     "lydia",
#     "stephen",
#     "cornelius",
#     "lazarus",
#     "martha",
#     "nicodemus",
#     "zacchaeus",
#     "caiaphas",
#     "pilate"
# ]

def _login(username: str) -> Client:
    client = Client()
    client.connect_client()

    client.send_request({"command": "login", "username": username})
    if client.get_server_response()["status"] != "success":
        client.send_request({"command": "register", "username": username})
        assert client.get_server_response()["status"] == "success" # automatically logs in bot

    return client

def _logout(client: Client) -> None:
    client.send_request({"command": "logout"})
    assert client.get_server_response()["status"] == "success"
    client.send_request({"command": "exit"})
    assert client.get_server_response()["status"] == "success"
    
def _build_random_order(side: Literal[OrderSide.BUY, OrderSide.SELL],
                        order_type: Literal[OrderType.LIMIT_ORDER, OrderType.MARKET_ORDER] | None = None, 
                        symbol: str | None = None,
                        ) -> dict:
    
    command = side.value.lower() # has to be buy or sell command

    assert command in ["buy", "sell"]

    if symbol is None:
        symbol = random.choice(list(VALID_SYMBOLS))

    if order_type is None:
        order_type = random.choice([OrderType.LIMIT_ORDER, OrderType.MARKET_ORDER])
    
    if order_type == OrderType.LIMIT_ORDER:
        price = str(random.randrange(1, 10000))
    else:
        price = None # client.py handles empty strings. For the tests, use None literals

    quantity = random.randrange(1, 10000)
    request = {
            "command": command,
            "symbol": symbol,
            "price": price,
            "quantity": quantity
        }
    return request

def _run_bot(username: str,
             order_algorithm: Callable[[OrderSide, OrderType | None, str | None], dict],
             command: Literal[MenuOption.BUY_STOCK, MenuOption.SELL_STOCK] = None, 
             order_type: Literal[OrderType.LIMIT_ORDER, OrderType.MARKET_ORDER] | None = None, 
             symbol: str | None = None) -> None:
    
    client = _login(username)
    assert client is not None

    if command:
        if command == MenuOption.BUY_STOCK:
            for i in range(10):
                order = order_algorithm(OrderSide.BUY, order_type, symbol)
                print(f"#{i + 1} Executing Thread: {threading.current_thread().name} | REQUEST: {order}")
                client.send_request(order)
                assert client.get_server_response()["status"] == "success"
        else:
            for i in range(10):
                order = order_algorithm(OrderSide.SELL, order_type, symbol)
                print(f"#{i + 1} Executing Thread: {threading.current_thread().name} | REQUEST: {order}")
                client.send_request(order)
                assert client.get_server_response()["status"] == "success"
        
        _logout(client)

    else:
        while True:
            command = MenuOption(random.randrange(1, 9))

            match command:
                case MenuOption.BUY_STOCK:
                    order = order_algorithm(OrderSide.BUY, order_type, symbol)
                    print(f"{threading.current_thread().name}: Executing BUY STOCK")
                    client.send_request(order)
                    assert client.get_server_response()["status"] == "success"
                case MenuOption.SELL_STOCK:
                    print(f"{threading.current_thread().name}: Executing SELL STOCK")
                    order = order_algorithm(OrderSide.SELL, order_type, symbol)
                    client.send_request(order)
                    assert client.get_server_response()["status"] == "success"
                case MenuOption.VIEW_OPEN_ORDERS:
                    print(f"{threading.current_thread().name}: Executing VIEW OPEN ORDERS")
                    client.send_request({"command": "view open orders"})
                    response = client.get_server_response()
                    assert response["status"] == "success"
                case MenuOption.VIEW_COMPLETED_ORDERS:
                    print(f"{threading.current_thread().name}: Executing VIEW COMPLETED ORDERS")
                    client.send_request({"command": "view completed orders"})
                    response = client.get_server_response()
                    assert response["status"] == "success"
                case MenuOption.VIEW_TRADE_HISTORY:
                    print(f"{threading.current_thread().name}: Executing VIEW TRADE HISTORY")
                    client.send_request({"command": "view trade history"})
                    response = client.get_server_response()
                    assert response["status"] == "success"
                case MenuOption.VIEW_ORDER_BOOK:
                    print(f"{threading.current_thread().name}: Executing VIEW ORDER BOOK")
                    client.send_request({"command": "view order book", "symbol": random.choice(list(VALID_SYMBOLS))})
                    response = client.get_server_response()
                    assert response["status"] == "success"
                case MenuOption.CANCEL_ORDER:
                    client.send_request({"command": "view open orders"})
                    response = client.get_server_response()
                    assert response["status"] == "success"
                    if len(response["data"]) > 0:
                        order: dict = random.choice(response["data"])
                        order_id = order["order_id"]
                        print(f"{threading.current_thread().name}: Executing CANCEL ORDER")
                        client.send_request({"command": "cancel order", "order_id": order_id})
                        response =  client.get_server_response()
                        assert response["status"] == "success"
                    else:
                        print(f"{threading.current_thread().name}: No orders were found for deletion")
                case MenuOption.LOGOUT:
                    print(f"{threading.current_thread().name}: Executing LOGOUT")
                    _logout(client)
                    break


def test_two_clients_submit_limit_orders_concurrently_with_random_symbols():
    adam_t = threading.Thread(target=_run_bot, args=("adam",_build_random_order, MenuOption.BUY_STOCK, OrderType.LIMIT_ORDER), name="Adam")
    eve_t = threading.Thread(target=_run_bot, args=("eve", _build_random_order, MenuOption.SELL_STOCK, OrderType.LIMIT_ORDER), name="Eve")

    adam_t.start()
    eve_t.start()

    adam_t.join()
    eve_t.join()


def test_two_clients_submit_limit_orders_concurrently_with_same_symbol_only():
    adam_t = threading.Thread(target=_run_bot, args=("adam",_build_random_order, MenuOption.BUY_STOCK, OrderType.LIMIT_ORDER, "AMD"), name="Adam")
    eve_t = threading.Thread(target=_run_bot, args=("eve", _build_random_order, MenuOption.SELL_STOCK, OrderType.LIMIT_ORDER, "AMD"), name="Eve")

    adam_t.start()
    eve_t.start()

    adam_t.join()
    eve_t.join()

def test_two_clients_submit_market_orders_with_random_symbols():
    adam_t = threading.Thread(target=_run_bot, args=("adam",_build_random_order, MenuOption.BUY_STOCK, OrderType.MARKET_ORDER), name="Adam")
    eve_t = threading.Thread(target=_run_bot, args=("eve", _build_random_order, MenuOption.SELL_STOCK, OrderType.MARKET_ORDER), name="Eve")

    adam_t.start()
    eve_t.start()

    adam_t.join()
    eve_t.join()

def test_two_clients_submit_mixed_orders_with_random_symbols():
    adam_t = threading.Thread(target=_run_bot, args=("adam",_build_random_order, MenuOption.BUY_STOCK, OrderType.MARKET_ORDER), name="Adam")
    eve_t = threading.Thread(target=_run_bot, args=("eve", _build_random_order, MenuOption.SELL_STOCK, OrderType.LIMIT_ORDER), name="Eve")

    adam_t.start()
    eve_t.start()

    adam_t.join()
    eve_t.join()

def test_multiple_bots_perform_different_actions():

    threads = [threading.Thread(target=_run_bot, args=(name,_build_random_order), name=name.title()) for name in BOT_NAMES]
    
    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join()




