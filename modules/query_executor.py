
import sqlite3
import time

import pandas as pd

from modules.database_manager import get_tables

from modules.sql_validator import (
    validate_sql,
    get_readonly_connection,
    configure_security,
    MAX_RESULT_ROWS
)


def execution_failure(message):

    return {
        "success": False,
        "data": None,
        "row_count": 0,
        "column_count": 0,
        "execution_time": 0.0,
        "row_limit_reached": False,
        "message": message,
        "executed_sql": ""
    }


def execute_query(sql):

    # Never trust previously validated SQL.
    # Validate again before every execution.

    validation = validate_sql(sql)

    if not validation["valid"]:

        return execution_failure(
            validation["message"]
        )

    safe_sql = validation["sql"]

    conn = None

    try:

        allowed_tables = get_tables()

        # Open a fresh read-only connection.

        conn = get_readonly_connection()

        # Apply security and timeout again.

        configure_security(
            conn,
            allowed_tables
        )

        start_time = time.perf_counter()

        # Execute only the validated SQL.

        cursor = conn.execute(safe_sql)

        columns = [
            description[0]
            for description in cursor.description
        ]

        rows = cursor.fetchmany(
            MAX_RESULT_ROWS
        )

        elapsed_time = (
            time.perf_counter() - start_time
        )

        # Convert database results to DataFrame.

        df = pd.DataFrame(
            rows,
            columns=columns
        )

        # Ensure unique output column names.

        unique_columns = []
        used_names = set()

        for column in df.columns:

            base_name = str(column)
            name = base_name
            counter = 2

            while name in used_names:

                name = f"{base_name}_{counter}"
                counter += 1

            used_names.add(name)
            unique_columns.append(name)

        df.columns = unique_columns

        return {
            "success": True,
            "data": df,
            "row_count": len(df),
            "column_count": len(df.columns),
            "execution_time": elapsed_time,
            "row_limit_reached": (
                len(df) >= MAX_RESULT_ROWS
            ),
            "message": (
                "Query executed successfully."
            ),
            "executed_sql": safe_sql
        }

    except sqlite3.OperationalError as e:

        error_message = str(e)

        if "interrupted" in error_message.lower():

            return execution_failure(
                "Query exceeded the allowed "
                "execution time and was interrupted."
            )

        return execution_failure(
            f"Database execution failed: "
            f"{error_message}"
        )

    except sqlite3.DatabaseError as e:

        return execution_failure(
            f"Database error: {e}"
        )

    except Exception as e:

        return execution_failure(
            f"Unexpected execution error: {e}"
        )

    finally:

        if conn is not None:

            conn.close()