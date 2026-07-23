class Metrics:
    def __init__(self):
        self.connected_clients: int = 0
        self.trades_executed: int = 0
        self.total_orders: int = 0
        self.active_orders: int = 0
        self.database_writes: int = 0

    def get_report_data(self) -> dict:
        data = {
            "connected_clients": self.connected_clients,
            "trades_executed": self.trades_executed,
            "total_orders": self.total_orders,
            "active_orders": self.active_orders,
            "database_writes": self.database_writes
        }

        return data
            
