from uuid import uuid4, UUID
from src.models.order import Order
from src.models.trade import Trade


class User:

    def __init__(self, name: str, user_id: UUID | None = None):

        self.name = name.strip()

        if user_id is None:
            self.user_id = uuid4()
        else:
            self.user_id = user_id
            
        self.open_orders: list[Order] = []
        self.completed_orders: list[Order] = []
        self.trades: list[Trade] = []
