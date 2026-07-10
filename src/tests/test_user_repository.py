from src.config.environment_loader import load_environment

load_environment()

from src.persistence.repositories.user_repository import save_user, get_users
from src.persistence.connection import get_db
from src.models.user import User

def test_save_user_to_database():

    user = User("Adam")

    db = get_db()

    save_user(db, user)

    db.execute("DELETE FROM users;")
    db.commit()
    db.close()

def test_get_users_from_database():

    adam = User("Adam")
    eve = User("Eve")

    db = get_db()

    save_user(db, adam)
    save_user(db, eve)

    users = get_users(db)

    assert isinstance(users, list)

    expected_number_of_users = 2
    assert len(users) == expected_number_of_users

    db.execute("DELETE FROM users;")
    db.commit()
    db.close()

