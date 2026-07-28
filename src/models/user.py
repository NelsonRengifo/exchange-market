from uuid import uuid4, UUID
from src.models.order import Order
from src.models.trade import Trade


class User:
    """
        Responsibility: Represent a user profile and all of their exchange history.
        Role: Allows access to the exchange, its API, and user related history.
        Owns: 
            - The user's open (active) orders on the exchange pending to be filled.
            - The user's completed orders (Filled and saved to DB).
            - The user's trade history (saved to DB).
            - The user's name (username to login) and their unique ID.
        Collaborates with: 
            - Application layer for authentication and session creation.
            - ExchangeManager for processing user requests.
        Does not do: process submitted orders, persist trades, handle request/response cycle.
        Invariants:
            - Every user has a unique identifier.
            - Open orders represent active orders currently on the exchange.
            - Completed orders are no longer active.
            - Every trade belongs to this user.

        Note: 
        - User objects are reconstructed during server startup.
        - Exchange state is restored before clients are allowed to interact with the system.
        - See exchange_loader.py for the reconstruction process.
    """
    def __init__(self, name: str, user_id: UUID | None = None):

        self.name = name.strip()

        if user_id is None:
            self.user_id = uuid4()
        else:
            self.user_id = user_id

        self.open_orders: list[Order] = []
        self.completed_orders: list[Order] = []
        self.trades: list[Trade] = []
