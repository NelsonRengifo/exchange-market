from src.models.order import Order


class OrderSnapshot:

    def __init__(self, order: Order):
        self.side = order.side
        self.original_quantity = order.original_quantity
        self.remaining_quantity = order.remaining_quantity
        self.price = order.price
        self.timestamp = order.timestamp
        self.id = order.id
        self.status = order.status
        self.user_id = order.user_id
        self.symbol = order.symbol
        self.order_type = order.order_type



    
