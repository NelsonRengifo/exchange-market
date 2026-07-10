from src.models.user import User
from src.persistence.sql_loader import load_sql
from psycopg import Connection
from psycopg.rows import namedtuple_row


def save_user(db: Connection, user: User) -> None:

    params = {"name": user.name.lower(), "user_id": user.user_id}
    sql = load_sql("user", "save_user")
    db.execute(sql, params)


def get_users(db: Connection) -> list[User]:

    users: list[User] = []

    sql = load_sql("user", "get_users")
    cursor = db.cursor(row_factory=namedtuple_row)
    cursor.execute(sql)
    rows = cursor.fetchall()

    for row in rows:
        users.append(User(row.name, row.user_id))

    cursor.close()

    return users


def get_user_by_name(db: Connection, name: str) -> User | None:
    
    params = {
        "name": name
    }
    sql = load_sql("user", "get_user_by_name")
    cursor = db.cursor(row_factory=namedtuple_row)
    cursor.execute(sql, params)
    row = cursor.fetchone()
    cursor.close()

    if row:
        return User(row.name, row.user_id)

    return None
