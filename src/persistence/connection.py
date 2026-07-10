import os
import psycopg
from psycopg import Connection
from src.exceptions.configuration import ConfigurationError


def get_db() -> Connection:

    connection_string = os.getenv("DATABASE_CONNECTION_STRING")

    if connection_string is None:
        raise ConfigurationError("DATABASE_CONNECTION_STRING environment variable is missing")

    return psycopg.connect(connection_string)
