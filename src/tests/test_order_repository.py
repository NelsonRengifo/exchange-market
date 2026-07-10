from src.config.environment_loader import load_environment

load_environment()

from src.persistence.repositories.order_repository import save_order, get_orders, update_order, delete_order
from src.persistence.repositories.user_repository import save_user
from src.persistence.connection import get_db
from src.models.order import Order
from src.models.user import User
from src.models.enums import OrderType, OrderSide, OrderStatus
from uuid import uuid4


def test_save_order_to_database():

    db = get_db()

    user_id = uuid4()
    user_name = "Adam"

    save_user(db, User(user_name, user_id)) # Order must be made by a User

    order_user_id = user_id
    quantity = 100
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    order_side = OrderSide.BUY

    order = Order(order_side, quantity, order_user_id, symbol, price, order_type)

    save_order(db, order)

    db.execute("DELETE FROM orders;")
    db.execute("DELETE FROM users;")
    db.commit()
    db.close()

def test_get_orders_from_database():

    db = get_db()

    user_id = uuid4()
    user_name = "Adam"

    save_user(db, User(user_name, user_id)) # Order must be made by a User

    order_user_id = user_id
    quantity = 100
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    order_side = OrderSide.BUY

    amd_order = Order(order_side, quantity, order_user_id, symbol, price, order_type)
    
    order_user_id = user_id
    quantity = 25
    price = 55
    symbol = "TSLA"
    order_type = OrderType.LIMIT_ORDER
    order_side = OrderSide.BUY

    tsla_order = Order(order_side, quantity, order_user_id, symbol, price, order_type)

    save_order(db, amd_order)
    save_order(db, tsla_order)

    orders = get_orders(db)
    assert isinstance(orders, list)
    
    expected_number_of_orders = 2
    assert len(orders) == expected_number_of_orders

    db.execute("DELETE FROM orders;")
    db.execute("DELETE FROM users;")
    db.commit()
    db.close()


def test_update_order_from_database():

    db = get_db()

    user_id = uuid4()
    user_name = "Adam"

    save_user(db, User(user_name, user_id)) # Order must be made by a User

    order_user_id = user_id
    quantity = 100
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    order_side = OrderSide.BUY
    order_id = uuid4()

    order = Order(order_side, quantity, order_user_id, symbol, price, order_type, order_id=order_id)

    save_order(db, order)

    new_order_status = OrderStatus.FILLED

    update_order(db, order_id, new_order_status, quantity)

    db.execute("DELETE FROM orders;")
    db.execute("DELETE FROM users;")
    db.commit()
    db.close()

def test_delete_order_from_database():

    db = get_db()

    user_id = uuid4()
    user_name = "Adam"

    save_user(db, User(user_name, user_id)) # Order must be made by a User

    order_user_id = user_id
    quantity = 100
    price = 75
    symbol = "AMD"
    order_type = OrderType.LIMIT_ORDER
    order_side = OrderSide.BUY
    order_id = uuid4()

    order = Order(order_side, quantity, order_user_id, symbol, price, order_type, order_id=order_id)

    save_order(db, order)

    delete_order(db, order_id)

    db.execute("DELETE FROM orders;")
    db.execute("DELETE FROM users;")
    db.commit()
    db.close()