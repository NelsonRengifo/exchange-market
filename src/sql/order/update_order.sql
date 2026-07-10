UPDATE orders
SET order_status = %(order_status)s,
    remaining_quantity = %(remaining_quantity)s
WHERE order_id = %(order_id)s;