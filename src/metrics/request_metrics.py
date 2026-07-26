class RequestMetrics:
    def __init__(self):
        self.lock_time: float = 0.0
        self.exchange_time: float = 0.0
        self.matching_time: float = 0.0
        self.persistence_time: float = 0.0