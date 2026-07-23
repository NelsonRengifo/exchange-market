# How much useful work can the system complete per unit of time?


from src.networking.client import Client
from src.config.bot_names import BOT_NAMES
from src.config.symbols import VALID_SYMBOLS
from time import time
from math import ceil
import threading
import random

class Throughput:
    
    def __init__(self, total_bots: int, orders_per_bot: int):
        self.total_bots: int = total_bots
        self.orders_per_bot: int = orders_per_bot
        self.time_elapsed: float = 0.0
        self.threads: list[threading.Thread] = [threading.Thread(target=self.thread_algorithm) for _ in range(total_bots)]
        self.symbols = list(VALID_SYMBOLS)

    def run(self):
        for thread in self.threads:
            thread.start()

        for thread in self.threads:
            thread.join()

    def thread_algorithm(self):
        # Connect & Login Bot
        # BOT_NAMES has all valid usernames
        client = Client()
        client.connect_client()
        client.send_request({"command": "login", "username": random.choice(BOT_NAMES)})
        client.get_server_response()

        # Prepare order and submit request n times
        for _ in range(self.orders_per_bot):
            order_side = random.choice(["buy", "sell"])
            order_price = random.randrange(1, 1000)
            order_quantity = random.randrange(1, 1000)
            order_symbol = random.choice(self.symbols)

            client.send_request({"command": order_side, "symbol": order_symbol, "price": order_price, "quantity": order_quantity})
            client.get_server_response()

        client.send_request({"command": "logout"})
        client.get_server_response()
        client.send_request({"command": "exit"})
        client.get_server_response()

    def build_report(self, old_metrics: dict, new_metrics: dict) -> None:
        time = self.time_elapsed / 60 # minutes

        print("\n------- Throughput Benchmark -------")
        print("\nConfiguration")
        print(f"\nTotal number of bots: {self.total_bots}")
        print(f"Total number of orders per bot: {self.orders_per_bot}")

        print("\nResults")
        print(f"\nTime: {ceil(time)} min")
        print(f"Total number of orders: {self.total_bots * self.orders_per_bot}")
        print(f"Total database writes: {new_metrics["database_writes"] - old_metrics["database_writes"]}")
        print(f"Total executed orders: {new_metrics["total_orders"] - old_metrics["total_orders"]}")
        print(f"Total executed trades: {new_metrics["trades_executed"] - old_metrics["trades_executed"]}")
        print(f"Orders per second: {(new_metrics["total_orders"] - old_metrics["total_orders"]) // self.time_elapsed}")
        print(f"Trades per second: {(new_metrics["trades_executed"] - old_metrics["trades_executed"]) // self.time_elapsed}")
        print(f"Database writes per second: {(new_metrics["database_writes"] - old_metrics["database_writes"]) // self.time_elapsed}")
        print("\n--------------------------------------")


if __name__ == "__main__":

    number_of_bots = 20
    number_of_orders_per_bot = 5000
    throughput = Throughput(number_of_bots, number_of_orders_per_bot)

    admin = Client()
    admin.connect_client()

    # Use "admin" bot to get old metrics via TCP request
    admin.send_request({"command": "get metrics"})
    old_report_data = admin.get_server_response()["data"]
    

    print("\nStarting Benchmark...")
    start = time()
    throughput.run()
    end = time()
    throughput.time_elapsed = end - start

    # get new metrics data
    admin.send_request({"command": "get metrics"})
    new_report_data = admin.get_server_response()["data"]

    throughput.build_report(old_report_data, new_report_data)

    # Close admin bot
    admin.send_request({"command": "exit"})
    admin.get_server_response()
    