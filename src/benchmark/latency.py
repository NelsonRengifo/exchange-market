# How long does one operation take?

from src.networking.client import Client
from src.config.bot_names import BOT_NAMES
from src.config.symbols import VALID_SYMBOLS
from time import time
from math import ceil
import threading
import random

class Latency:

    def __init__(self, total_bots: int, orders_per_bot: int):
        self.total_bots: int = total_bots
        self.orders_per_bot: int = orders_per_bot
        self.time_elapsed: float = 0.0
        self.total_executed_orders: int = 0
        self.threads: list[threading.Thread] = [threading.Thread(target=self.thread_algorithm) for _ in range(total_bots)]
        self.symbols = list(VALID_SYMBOLS)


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


    def calculate_median(self, time_per_order: list[float]) -> float:
        sorted_times = sorted(time_per_order)
        middle_index = ceil(len(sorted_times) / 2) - 1

        if len(sorted_times) % 2 == 0:
            median = (sorted_times[middle_index] + sorted_times[middle_index + 1]) / 2
        else:
            median = sorted_times[middle_index]

        return median


    def calculate_P95(self, time_per_order: list[float]) -> float:
        sorted_times = sorted(time_per_order)
        index = ceil(len(sorted_times) * 0.95) - 1
        return sorted_times[index]


    def calculate_P99(self, time_per_order: list[float]) -> float:
        sorted_times = sorted(time_per_order)
        index = ceil(len(sorted_times) * 0.99) - 1
        return sorted_times[index]
    

    def build_report(self, report: dict) -> None:
            time = self.time_elapsed / 60 # seconds to minutes
            time_per_order = report["time_per_request"]
    
            print("\n------------ Latency Benchmark ------------")
            print("\nConfiguration")
            print(f"\nTotal number of bots: {self.total_bots}")
            print(f"Total number of orders per bot: {self.orders_per_bot}")
    
            print("\nResults")
            print(f"\nTime: {ceil(time)} min")
            print(f"Total number of executed orders: {self.total_executed_orders}")
            print(f"Average Latency: {round((sum(time_per_order) / len(time_per_order)), 2)} ms") # seconds to milliseconds
            print(f"Median (P50): {round(self.calculate_median(time_per_order), 2)} ms")
            print(f"P95: {round(self.calculate_P95(time_per_order), 2)} ms")
            print(f"P99: {round(self.calculate_P99(time_per_order), 2)} ms")
            print(f"Maximum Latency: {round(max(time_per_order), 2)} ms")
            print("\n--------------------------------------------")


if __name__ == "__main__":

    number_of_bots = 20
    number_of_orders_per_bot = 5000
    latency = Latency(number_of_bots, number_of_orders_per_bot)

    admin = Client()
    admin.connect_client()

    print("\nStarting Benchmark...")
    start = time()
    latency.run()
    end = time()
    latency.time_elapsed = end - start

    # Use "admin" bot to get metrics via TCP request
    admin.send_request({"command": "get metrics"})
    report_data = admin.get_server_response()["data"]

    latency.build_report(report_data)

    # Close admin bot
    admin.send_request({"command": "exit"})
    admin.get_server_response()
