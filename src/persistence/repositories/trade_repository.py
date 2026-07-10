from src.models.trade import Trade
from src.persistence.sql_loader import load_sql
from psycopg import Connection
from psycopg.rows import namedtuple_row


def save_trade(db: Connection, trade: Trade) -> None:
    params = {
        "buyer_order_id": trade.buyer_order_id,
        "seller_order_id": trade.seller_order_id,
        "trade_quantity": trade.quantity,
        "trade_price": trade.price,
        "created_at": trade.timestamp,
        "trade_id": trade.id,
        "trade_symbol": trade.symbol
    }
    sql = load_sql("trade", "save_trade")
    db.execute(sql, params)
        


def get_trades(db: Connection) -> list[Trade]:

    trades: list[Trade] = []

    sql = load_sql("trade", "get_trades")
    cursor = db.cursor(row_factory=namedtuple_row)
    cursor.execute(sql)
    rows = cursor.fetchall()

    for row in rows:
        trades.append(Trade(
            row.trade_symbol,
            row.buyer_order_id,
            row.seller_order_id,
            row.trade_quantity,
            row.trade_price,
            row.trade_id,
            row.created_at))

    cursor.close()

    return trades
