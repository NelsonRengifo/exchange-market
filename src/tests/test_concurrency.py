from src.networking.client import Client
from src.config.symbols import VALID_SYMBOLS
import threading
import random

def _login(username: str) -> Client:
    client = Client()
    client.connect_client()
    client.send_request({"command": "login", "username": username})
    assert client.get_server_response()["status"] == "success"
    return client

def _logout(client: Client) -> None:
    client.send_request({"command": "logout"})
    assert client.get_server_response()["status"] == "success"
    client.send_request({"command": "exit"})
    assert client.get_server_response()["status"] == "success"
    
def _build_random_order() -> dict:
    command = random.choice(["buy", "sell"])
    symbol = random.choice(list(VALID_SYMBOLS))
    price = str(random.randrange(1, 100))
    quantity = random.randrange(1, 500)
    request = {
            "command": command,
            "symbol": symbol,
            "price": price,
            "quantity": quantity
        }
    return request

def _run_bot(username: str) -> None:
    client = _login(username)
    
    assert client is not None

    for i in range(10):
        print(f"\n#{i + 1} Executing Thread: {threading.current_thread().name}")
        client.send_request(_build_random_order())
        assert client.get_server_response()["status"] == "success"
    
    _logout(client)
       
def test_two_clients_submit_orders_concurrently():
    adam_t = threading.Thread(target=_run_bot, args=("adam",), name="Adam")
    eve_t = threading.Thread(target=_run_bot, args=("eve",), name="Eve")

    adam_t.start()
    eve_t.start()

    adam_t.join()
    eve_t.join()


    


