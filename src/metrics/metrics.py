# Refactor: Handle benchmark request from client request.
# currently, clients and bots see the times metrics which only benchmark requests should see (bots)

class Metrics:
    def __init__(self):
        self.connected_clients: int = 0
        self.trades_executed: int = 0
        self.total_orders: int = 0
        self.active_orders: int = 0
        self.database_writes: int = 0

        # All times are in milliseconds
        # These metrics are reset after every request
        self.exchange_times: list[float] = []
        self.matching_times: list[float] = []
        self.persistence_times: list[float] = []
        self.lock_times: list[float] = []
        self.time_per_request: list[float] = []


    def get_report_data(self) -> dict:
        exchange_times = self.exchange_times.copy()
        matching_times = self.matching_times.copy()
        persistence_times = self.persistence_times.copy()
        lock_times = self.lock_times.copy()
        time_per_request = self.time_per_request.copy()

        data = {
            "connected_clients": self.connected_clients,
            "trades_executed": self.trades_executed,
            "total_orders": self.total_orders,
            "active_orders": self.active_orders,
            "database_writes": self.database_writes,
            "exchange_times": exchange_times,
            "matching_times": matching_times,
            "persistence_times": persistence_times,
            "lock_times": lock_times,
            "time_per_request": time_per_request
        }
        
        self.exchange_times.clear()
        self.matching_times.clear()
        self.persistence_times.clear()
        self.lock_times.clear()
        self.time_per_request.clear()

        return data

            
