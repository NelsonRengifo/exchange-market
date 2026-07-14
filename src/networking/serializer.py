from src.models.order import Order
from src.models.trade import Trade


def serialize_orders(orders: list[Order]) -> list[dict]:
    data = []

    for order in orders:
        if order.price is None:
            price = None
        else:
            price = float(order.price)

        data.append({
            "side": order.side.value,
            "original_quantity": order.original_quantity,
            "remaining_quantity": order.remaining_quantity,
            "price": price,
            "created_at": str(order.timestamp.date),
            "status": order.status.value,
            "symbol": order.symbol,
            "order_type": order.order_type.value,
            "order_id": str(order.id)
        })

    return data

def serialize_trades(trades: list[Trade]) -> list[dict]:
    data = []

    

    for trade in trades:
        if trade.price is None:
            price = None
        else:
            price = float(trade.price)

        data.append({
            "buyer_order_id": str(trade.buyer_order_id),
            "seller_order_id": str(trade.seller_order_id),
            "quantity": trade.quantity,
            "price": price,
            "created_at": str(trade.timestamp.date),
            "trade_id": str(trade.id),
            "symbol": trade.symbol
        })

    return data