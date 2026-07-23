from src.persistence.repositories.order_repository import save_order, update_order, delete_order, get_order_by_id
from src.persistence.repositories.user_repository import save_user
from src.persistence.repositories.trade_repository import save_trade
from src.models.order import Order
from src.models.user import User
from src.models.trade import Trade
from src.metrics.metrics import Metrics
from psycopg import Connection
from uuid import UUID

# Future Refactor:

# persist_trade_execution() currently reloads orders from the database.

# Once ExchangeManager exposes the updated buyer and seller Order objects,
# pass them directly to avoid unnecessary database reads.

class PersistenceManager:

    def __init__(self, db_connection: Connection, metrics: Metrics):
        self.db: Connection = db_connection
        self.metrics = metrics

    def insert_new_order(self, order: Order) -> None:

        try:
            save_order(self.db, order)
            self.db.commit()
            self.metrics.database_writes += 1
        except Exception:
            self.db.rollback()
            raise

    def update_order(self, order: Order) -> None:
        
        try:
            update_order(self.db, order.id, order.status, order.remaining_quantity)
            self.db.commit()
            self.metrics.database_writes += 1
        except Exception:
            self.db.rollback()
            raise


    def persist_cancel_order(self, order_id: UUID) -> None:

        try:
            delete_order(self.db, order_id)
            self.db.commit()
            self.metrics.database_writes += 1
        except Exception:
            self.db.rollback()
            raise


    def persist_new_user(self, user: User) -> None:

        try:
            save_user(self.db, user)
            self.db.commit()
            self.metrics.database_writes += 1
        except Exception:
            self.db.rollback()
            raise


    def persist_trade_execution(self, trade: Trade) -> None:
        # If order is None -> Market Order -> Ignore
        try:
            # update buyer order 
            buyer_order = get_order_by_id(self.db, trade.buyer_order_id)
            
            if buyer_order:
                update_order(self.db, buyer_order.order_id, buyer_order.order_status, buyer_order.remaining_quantity)
            
            # update seller order
            seller_order = get_order_by_id(self.db, trade.seller_order_id)
            
            if seller_order:
                update_order(self.db, seller_order.order_id, seller_order.order_status, seller_order.remaining_quantity)
            
            save_trade(self.db, trade)

            self.db.commit()

            self.metrics.database_writes += 1

        except Exception:
            self.db.rollback()
            raise