INSERT INTO orders (
order_side, 
original_quantity, 
remaining_quantity, 
order_price, 
created_at, 
order_id, 
order_status, 
user_id, 
order_symbol, 
order_type)
VALUES (
%(order_side)s, 
%(original_quantity)s,
%(remaining_quantity)s,
%(order_price)s,
%(created_at)s,
%(order_id)s,
%(order_status)s,
%(user_id)s,
%(order_symbol)s,
%(order_type)s);