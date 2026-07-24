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
        self.time_per_order: list[float] = []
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

            # Record elapsed time per request
            start = time()
            client.send_request({"command": order_side, "symbol": order_symbol, "price": order_price, "quantity": order_quantity})
            client.get_server_response()
            end = time()
            self.time_per_order.append(end - start)

        client.send_request({"command": "logout"})
        client.get_server_response()
        client.send_request({"command": "exit"})
        client.get_server_response()


    def calculate_median(self) -> float:
        sorted_times = sorted(self.time_per_order)
        middle_index = ceil(len(sorted_times) / 2) - 1

        if len(sorted_times) % 2 == 0:
            median = (sorted_times[middle_index] + sorted_times[middle_index + 1]) / 2
        else:
            median = sorted_times[middle_index]

        return median * 1000 # convert to ms


    def calculate_P95(self) -> float:
        sorted_times = sorted(self.time_per_order)
        index = ceil(len(sorted_times) * 0.95) - 1
        return sorted_times[index] * 1000 # convert to ms


    def calculate_P99(self) -> float:
        sorted_times = sorted(self.time_per_order)
        index = ceil(len(sorted_times) * 0.99) - 1
        return sorted_times[index] * 1000 # convert to ms
    

    def build_report(self) -> None:
            time = self.time_elapsed / 60 # seconds to minutes
    
            print("\n------------ Latency Benchmark ------------")
            print("\nConfiguration")
            print(f"\nTotal number of bots: {self.total_bots}")
            print(f"Total number of orders per bot: {self.orders_per_bot}")
    
            print("\nResults")
            print(f"\nTime: {ceil(time)} min")
            print(f"Total number of orders: {self.total_bots * self.orders_per_bot}")
            print(f"Average Latency: {(sum(self.time_per_order) / len(self.time_per_order)) * 1000} ms") # seconds to milliseconds
            print(f"Median (P50): {self.calculate_median():2f} ms")
            print(f"P95: {self.calculate_P95():2f} ms")
            print(f"P99: {self.calculate_P99():2f} ms")
            print(f"Maximum Latency: {max(self.time_per_order) * 1000} ms")
            print("\n--------------------------------------------")


if __name__ == "__main__":

    number_of_bots = 20
    number_of_orders_per_bot = 5000
    latency = Latency(number_of_bots, number_of_orders_per_bot)

    print("\nStarting Benchmark...")
    start = time()
    latency.run()
    end = time()
    latency.time_elapsed = end - start

    latency.build_report()
