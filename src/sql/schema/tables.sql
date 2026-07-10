-- REFACTOR:
-- user profile should never be deleted. instead, use a is_active BOOl
-- orders and trades should never be deleted
-- remove cascade effects
-- revisit the user creation logic to handle new column


CREATE TABLE IF NOT EXISTS users
(
    name TEXT NOT NULL UNIQUE,
    user_id UUID PRIMARY KEY 
);

CREATE TABLE IF NOT EXISTS orders
(
    order_side TEXT CHECK (order_side IN ('BUY', 'SELL')),
    original_quantity INTEGER NOT NULL,
    remaining_quantity INTEGER NOT NULL,
    order_price NUMERIC,
    created_at TIMESTAMPTZ NOT NULL,
    order_id UUID PRIMARY KEY,
    order_status TEXT CHECK (order_status IN ('OPEN', 'CANCELLED', 'PARTIALLY_FILLED', 'FILLED')),
    user_id UUID NOT NULL,
    order_symbol TEXT NOT NULL,
    order_type TEXT CHECK(order_type IN ('MARKET_ORDER', 'LIMIT_ORDER')),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS trades 
(
    buyer_order_id UUID NOT NULL,
    seller_order_id UUID NOT NULL,
    trade_quantity INTEGER NOT NULL,
    trade_price NUMERIC NOT NULL,
    created_at TIMESTAMPTZ NOT NULL,
    trade_id UUID PRIMARY KEY,
    trade_symbol TEXT NOT NULL,
    FOREIGN KEY (buyer_order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (seller_order_id) REFERENCES orders(order_id) ON DELETE CASCADE
);