from uuid import UUID, uuid4
from decimal import Decimal
from datetime import datetime, timezone


class Trade:
    """
        Responsibility: Represent an executed trade between 2 orders and store the immutable details of the transaction.
        Role: Act as proof (DB record) of a transaction between a buyer and a seller.
        Owns: The data of the trade, who was the buyer, who was the seller, and the information regarding the transaction.
        Collaborates with: The ExchangeManager, MatchingEngine, User, and PersistenceManager.
        Does not do: perform the matching, update user profiles, or update the database.
        Invariants: 
            - Every trade references one buyer order and one seller order.
            - The price can never be None. Meaning, Market orders cannot match with other Market orders.
        
        Note: Some attributes like (created_at, trade_id) are None. 
              This is to allow the class the flexibility of reconstructing trades from the database
              when the server is restarted and also create new orders at runtime. 
    """

    def __init__(self, 
                 symbol: str, 
                 buyer_order_id: UUID, 
                 seller_order_id: UUID, 
                 quantity: int, 
                 price: Decimal, 
                 trade_id: UUID | None = None, 
                 created_at: datetime | None = None):

        self.buyer_order_id = buyer_order_id
        self.seller_order_id = seller_order_id
        self.quantity = quantity
        self.price = price

        if created_at is None:
            self.timestamp = datetime.now(timezone.utc)
        else:
            self.timestamp = created_at
        
        if trade_id is None:
            self.id = uuid4()
        else:
            self.id = trade_id
            
        self.symbol = symbol.upper()

    def __repr__(self):
        return (f"""
            buyer order id = {self.buyer_order_id}
            seller order id = {self.seller_order_id}
            quantity = {self.quantity}
            price = {self.price}
            timestamp = {self.timestamp}
            trade id = {self.id}
            symbol = {self.symbol}
            """)
