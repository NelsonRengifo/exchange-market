from uuid import UUID, uuid4
from decimal import Decimal
from datetime import datetime, timezone


class Trade:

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
