from src.models.order import Order
from src.models.enums import OrderStatus, OrderSide, OrderType
from src.persistence.sql_loader import load_sql
from psycopg import Connection
from psycopg.rows import namedtuple_row
from uuid import UUID


def save_order(db: Connection, order: Order) -> None:

    params = {
        "order_side": order.side,
        "original_quantity": order.original_quantity,
        "remaining_quantity": order.remaining_quantity,
        "order_price": order.price,
        "created_at": order.timestamp,
        "order_id": order.id,
        "order_status": order.status,
        "user_id": order.user_id,
        "order_symbol": order.symbol,
        "order_type": order.order_type
    }

    sql = load_sql("order", "save_order")
    db.execute(sql, params)
   

def update_order(db: Connection, order_id: UUID, status: OrderStatus, remaining_quantity: int) -> None:
    
    params = {
        "order_status": status,
        "order_id": order_id,
        "remaining_quantity": remaining_quantity
    }

    sql = load_sql("order", "update_order")
    db.execute(sql, params)


def delete_order(db: Connection, order_id: UUID) -> None:

    params = {
        "order_id": order_id
    }

    sql = load_sql("order", "delete_order")
    db.execute(sql, params)
    

def get_orders(db: Connection) -> list[Order]:

    orders: list[Order] = []

    sql = load_sql("order", "get_orders")
    cursor = db.cursor(row_factory=namedtuple_row)
    cursor.execute(sql)
    rows = cursor.fetchall()

    for row in rows:

        order_status = OrderStatus(row.order_status)
        order_side = OrderSide(row.order_side)
        order_type = OrderType(row.order_type)

        orders.append(Order(
            order_side,
            row.original_quantity,
            row.user_id,
            row.order_symbol,
            row.order_price,
            order_type,
            row.remaining_quantity,
            row.created_at,
            row.order_id,
            order_status
        ))

    cursor.close()

    return orders


def get_order_by_id(db: Connection, order_id: UUID) -> Order | None:

    params = {
        "order_id": order_id
    }
    sql = load_sql("order", "get_order_by_id")
    cursor = db.cursor(row_factory=namedtuple_row)
    cursor.execute(sql, params)
    return cursor.fetchone()
    
