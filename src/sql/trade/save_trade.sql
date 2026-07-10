INSERT INTO trades (
    buyer_order_id, 
    seller_order_id, 
    trade_quantity,
    trade_price,
    created_at,
    trade_id,
    trade_symbol
    )
VALUES (
    %(buyer_order_id)s, 
    %(seller_order_id)s,
    %(trade_quantity)s,
    %(trade_price)s,
    %(created_at)s,
    %(trade_id)s,
    %(trade_symbol)s
    );