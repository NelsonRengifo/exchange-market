# Where is the exchange spending most of its time?

# Persistence and Lock are the most time consuming
# Persistence occurs inside the critical section
# Improving Persistence time automatically improves Lock waiting times

from src.networking.client import Client
from src.config.bot_names import BOT_NAMES
from src.config.symbols import VALID_SYMBOLS
from time import time
from math import ceil
import threading
import random

class Profiling:

    def __init__(self, total_bots: int, orders_per_bot: int):
        self.total_bots: int = total_bots
        self.orders_per_bot: int = orders_per_bot
        self.time_elapsed: float = 0.0
        self.threads: list[threading.Thread] = [threading.Thread(target=self.thread_algorithm) for _ in range(total_bots)]
        self.symbols = list(VALID_SYMBOLS)
        self.total_executed_orders: int = 0


    def run(self):
        for thread in self.threads:
            thread.start()

        for thread in self.threads:
            thread.join()

    def thread_algorithm(self):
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

            self.total_executed_orders += 1

        client.send_request({"command": "logout"})
        client.get_server_response()
        client.send_request({"command": "exit"})
        client.get_server_response()

    def build_report(self, report: dict) -> None:
        time = self.time_elapsed / 60 # seconds to minutes

        # print(report)
        
        exchange_times = report["exchange_times"]
        matching_times = report["matching_times"]
        persistence_times = report["persistence_times"]
        time_per_order = report["time_per_request"]
        lock_times = report["lock_times"]

        # print(f"Request time: {time_per_order[0]} ms")    
        # print(f"\nExchange times: {exchange_times[0]} ms")
        # print(f"Matching times: {matching_times[0]} ms")
        # print(f"Persistence times: {persistence_times[0]} ms")
        # print(f"Lock times: {lock_times[0]} ms")

        avg_request_time = sum(time_per_order) / len(time_per_order)
        avg_exchange_time = sum(exchange_times) / len(exchange_times)
        avg_matching_time = sum(matching_times) / len(matching_times)
        avg_persistence_time = sum(persistence_times) / len(persistence_times)
        avg_lock_time = sum(lock_times) / len(lock_times)

        print("\n------------ Profiling Benchmark ------------")
        print("\nConfiguration")
        print(f"\nTotal number of bots: {self.total_bots}")
        print(f"Total number of orders per bot: {self.orders_per_bot}")

        print("\nResults")
        print(f"\nTime: {ceil(time)} min")
        print(f"Total number of orders: {self.total_bots * self.orders_per_bot}")
        print(f"Total executed orders: {self.total_executed_orders}")
        print(f"\nRequest: {round(avg_request_time, 2)} ms")
        print(f"Exchange: {round((avg_exchange_time / avg_request_time) * 100, 2)}%")
        print(f"Matching: {round((avg_matching_time / avg_request_time) * 100, 2)}%")
        print(f"Persistence: {round((avg_persistence_time / avg_request_time) * 100, 2)}%")
        print(f"Lock: {round((avg_lock_time / avg_request_time) * 100, 2)}%")
        print("\n--------------------------------------------")


if __name__ == "__main__":

    number_of_bots = 20
    number_of_orders_per_bot = 5000
    profiling = Profiling(number_of_bots, number_of_orders_per_bot)

    admin = Client()
    admin.connect_client()

    print("\nStarting Benchmark...")
    start = time()
    profiling.run()
    end = time()
    profiling.time_elapsed = end - start

    # Use "admin" bot to get metrics via TCP request
    admin.send_request({"command": "get metrics"})
    report_data = admin.get_server_response()["data"]

    profiling.build_report(report_data)

    # Close admin bot
    admin.send_request({"command": "exit"})
    admin.get_server_response()