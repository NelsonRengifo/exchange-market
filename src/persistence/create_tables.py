from src.config.environment_loader import load_environment

load_environment()

from src.persistence.connection import get_db
from src.persistence.sql_loader import load_sql

def create_tables() -> None:
    
    db = get_db()
    
    sql = load_sql("schema", "tables")

    try:
        db.execute(sql)
        db.commit()
    except Exception:
        db.rollback()
        raise


if __name__ == "__main__":
    create_tables()