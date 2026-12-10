
import json

from modules.database_manager import (
    get_connection,
    get_tables
)


def quote_identifier(name):
    return '"' + str(name).replace('"', '""') + '"'


def get_table_schema(table_name):

    if table_name not in get_tables():
        raise ValueError("Table does not exist.")

    conn = get_connection()
    conn.row_factory = __import__("sqlite3").Row

    try:
        safe_table = quote_identifier(table_name)

        columns = conn.execute(
            f"PRAGMA table_info({safe_table})"
        ).fetchall()

        row_count = conn.execute(
            f"SELECT COUNT(*) FROM {safe_table}"
        ).fetchone()[0]

        foreign_keys = conn.execute(
            f"PRAGMA foreign_key_list({safe_table})"
        ).fetchall()

        schema = {
            "table_name": table_name,
            "row_count": row_count,
            "columns": [],
            "foreign_keys": [
                dict(fk) for fk in foreign_keys
            ]
        }

        for column in columns:

            column_info = {
                "name": column["name"],
                "data_type": column["type"],
                "not_null": bool(column["notnull"]),
                "primary_key": bool(column["pk"])
            }

            schema["columns"].append(column_info)

        return schema

    finally:
        conn.close()


def get_database_schema(selected_tables=None):

    available = get_tables()
    chosen = available if selected_tables is None else list(dict.fromkeys(selected_tables))
    if not chosen:
        raise ValueError("Select at least one table.")
    if any(table not in available for table in chosen):
        raise ValueError("Selected table does not exist.")

    return {
        "database_dialect": "SQLite",
        "tables": [
            get_table_schema(table)
            for table in chosen
        ]
    }


def get_categorical_values(
    table_name,
    column_name,
    max_values=10
):

    schema = get_table_schema(table_name)

    valid_columns = [
        col["name"]
        for col in schema["columns"]
    ]

    if column_name not in valid_columns:
        raise ValueError("Column does not exist.")

    safe_table = quote_identifier(table_name)
    safe_column = quote_identifier(column_name)

    conn = get_connection()

    try:
        query = f"""
        SELECT DISTINCT {safe_column}
        FROM {safe_table}
        WHERE {safe_column} IS NOT NULL
        LIMIT ?
        """

        values = conn.execute(
            query,
            (max_values + 1,)
        ).fetchall()

        if len(values) > max_values:
            return None

        return [row[0] for row in values]

    finally:
        conn.close()


def generate_schema_context(selected_tables=None, compact=False):

    schema = get_database_schema(selected_tables)

    excluded_terms = (
        "name", "email", "phone",
        "address", "password", "salary",
        "income", "birth", "ssn"
    )

    for table in schema["tables"]:

        for column in table["columns"]:

            name = column["name"].lower()

            if column["primary_key"]:
                continue

            if any(term in name for term in excluded_terms):
                continue

            if name.endswith("id") or name.endswith("number"):
                continue

            if "TEXT" in column["data_type"].upper():

                values = get_categorical_values(
                    table["table_name"],
                    column["name"]
                )

                if values is not None:
                    column["possible_values"] = values

    if compact:
        for table in schema["tables"]:
            for column in table["columns"]:
                for flag in ("not_null", "primary_key"):
                    if not column.get(flag):
                        column.pop(flag, None)
        return json.dumps(schema, separators=(",", ":"), default=str)

    return json.dumps(
        schema,
        indent=2,
        default=str
    )