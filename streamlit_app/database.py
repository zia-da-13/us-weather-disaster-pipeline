import os
from pathlib import Path

import pandas as pd
import psycopg
from dotenv import load_dotenv


def get_project_root():
    return Path(__file__).resolve().parents[1]


def get_database_connection():
    project_root = get_project_root()
    load_dotenv(project_root / ".env")

    connection_settings = {
        "host": os.getenv("DB_HOST"),
        "port": os.getenv("DB_PORT"),
        "dbname": os.getenv("DB_NAME"),
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD"),
        "connect_timeout": 10,
    }

    connection = psycopg.connect(**connection_settings)
    connection.read_only = True

    return connection


def test_database_connection():
    with get_database_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_database();")
            database_name = cursor.fetchone()[0]

    return database_name


def execute_query(query, parameters=None):
    with get_database_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query, parameters)

            records = cursor.fetchall()
            column_names = [column.name for column in cursor.description]

    return pd.DataFrame(records, columns=column_names)
