
import sqlite3
import re
from pathlib import Path

import pandas as pd


DATABASE_PATH = Path("database/analytics.db")


def get_connection():
    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    return sqlite3.connect(DATABASE_PATH)


def validate_table_name(table_name):
    if not re.fullmatch(
        r"[A-Za-z_][A-Za-z0-9_]*",
        table_name
    ):
        raise ValueError("Invalid table name.")


def import_csv_to_database(
    uploaded_file,
    table_name
):
    validate_table_name(table_name)

    df = read_csv_with_fallback(uploaded_file)

    if df.empty:
        raise ValueError("Dataset is empty.")

    conn = get_connection()

    try:
        df.to_sql(
            table_name,
            conn,
            if_exists="fail",
            index=False
        )

        return df.shape

    finally:
        conn.close()


def get_tables():
    conn = get_connection()

    try:
        query = """
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name NOT LIKE 'sqlite_%'
        ORDER BY name
        """

        tables = pd.read_sql_query(query, conn)

        return tables["name"].tolist()

    finally:
        conn.close()


def preview_table(table_name):
    validate_table_name(table_name)

    if table_name not in get_tables():
        raise ValueError("Table does not exist.")

    conn = get_connection()

    try:
        query = f'SELECT * FROM "{table_name}" LIMIT 10'

        return pd.read_sql_query(query, conn)

    finally:
        conn.close()

def read_csv_with_fallback(uploaded_file):

    encodings = [
        "utf-8-sig",
        "utf-8",
        "cp1252",
        "latin-1"
    ]

    for encoding in encodings:

        try:

            uploaded_file.seek(0)

            df = pd.read_csv(
                uploaded_file,
                encoding=encoding
            )

            return df

        except UnicodeDecodeError:

            continue

    raise ValueError(
        "Unable to decode CSV file."
    )