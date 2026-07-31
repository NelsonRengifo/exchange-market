from src.models.order import Order


class OrderSnapshot:
    """
        Responsibility: Capture an immutable snapshot of an order's current state.
        Role: Provides a stable view of an order that can be safely returned to clients without exposing the live Order object
        Owns: A copy of an order's state at the moment the snapshot was created.
        Collaborates with: The ExchangeManager and Commands to give the client the state of the specific order book.
        Does not do: 
            - Modify the original Order.
            - Participate in matching.
            - Update exchange state.
            - Replace the original Order object.

        Design Notes:

        The exchange continues modifying Order objects while processing
        new requests.

        Returning the live Order object could expose partially updated
        state to clients.

        OrderSnapshot copies the current state so the client always
        receives a consistent view of the order book.

    """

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
