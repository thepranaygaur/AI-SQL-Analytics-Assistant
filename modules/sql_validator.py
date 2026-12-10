
import sqlite3
import time

import sqlglot
from sqlglot import exp
from sqlglot.optimizer.scope import traverse_scope

from modules.database_manager import (
    DATABASE_PATH,
    get_tables
)


MAX_RESULT_ROWS = 1000
MAX_SQL_LENGTH = 20000
QUERY_TIMEOUT = 5


ALLOWED_FUNCTIONS = {
    "abs", "avg", "count", "sum", "total",
    "min", "max", "round", "coalesce",
    "nullif", "ifnull", "iif",
    "lower", "upper", "length",
    "trim", "ltrim", "rtrim",
    "substr", "substring", "replace",
    "instr", "typeof",
    "date", "time", "datetime",
    "strftime", "julianday", "unixepoch",
    "rank", "dense_rank", "row_number",
    "lag", "lead", "ntile",
    "first_value", "last_value",
    "nth_value", "percent_rank", "cume_dist",
    "group_concat", "like", "glob"
}


BLOCKED_NODES = {
    "Insert", "Update", "Delete",
    "Drop", "Create", "Alter",
    "TruncateTable", "Command",
    "Attach", "Detach", "Pragma",
    "Transaction", "Commit", "Rollback",
    "Grant", "Revoke", "Merge",
    "Copy", "Into", "Execute",
    "Set", "Use"
}


def failure(message):

    return {
        "valid": False,
        "sql": "",
        "tables": [],
        "message": message,
        "row_limit": MAX_RESULT_ROWS
    }


def get_readonly_connection():

    database_uri = (
        DATABASE_PATH.resolve().as_uri()
        + "?mode=ro"
    )

    conn = sqlite3.connect(
        database_uri,
        uri=True,
        timeout=2
    )

    conn.execute("PRAGMA query_only = ON")

    return conn


def configure_security(conn, allowed_tables):

    allowed_tables = {
        table.casefold()
        for table in allowed_tables
    }

    def authorizer(
        action,
        arg1,
        arg2,
        database_name,
        trigger_name
    ):

        if action == sqlite3.SQLITE_SELECT:

            return sqlite3.SQLITE_OK

        if action == sqlite3.SQLITE_READ:

            table_name = (arg1 or "").casefold()

            if table_name not in allowed_tables:

                return sqlite3.SQLITE_DENY

            # Standard column-level read access.

            if database_name == "main":

                return sqlite3.SQLITE_OK

            # SQLite may return no database name
            # when no specific column is referenced.
            # Examples: COUNT(*) and literal SELECT.

            if database_name is None and arg2 == "":

                return sqlite3.SQLITE_OK

            return sqlite3.SQLITE_DENY

        if action == sqlite3.SQLITE_FUNCTION:

            function_name = (
                arg2 or arg1 or ""
            ).casefold()

            if function_name in ALLOWED_FUNCTIONS:

                return sqlite3.SQLITE_OK

            return sqlite3.SQLITE_DENY

        # Deny all other operations by default.

        return sqlite3.SQLITE_DENY

    conn.set_authorizer(authorizer)

    deadline = time.monotonic() + QUERY_TIMEOUT

    def progress_handler():

        if time.monotonic() > deadline:

            return 1

        return 0

    conn.set_progress_handler(
        progress_handler,
        1000
    )


def validate_sql(sql):

    if not isinstance(sql, str):

        return failure("SQL must be a string.")

    sql = sql.strip()

    if not sql:

        return failure("SQL query is empty.")

    if len(sql) > MAX_SQL_LENGTH:

        return failure("SQL query is too long.")

    # Step 1: Parse SQL into an AST.

    try:

        statements = sqlglot.parse(
            sql,
            read="sqlite"
        )

    except Exception as e:

        return failure(
            f"SQL parsing failed: {e}"
        )

    # Step 2: Allow exactly one statement.

    if (
        len(statements) != 1
        or statements[0] is None
    ):

        return failure(
            "Only one SQL statement is allowed."
        )

    tree = statements[0]

    # Step 3: Allow analytical queries only.

    if not isinstance(
        tree,
        (
            exp.Select,
            exp.Union,
            exp.Intersect,
            exp.Except
        )
    ):

        return failure(
            "Only read-only SELECT queries "
            "are allowed."
        )

    # Step 4: Inspect the complete AST.

    for node in tree.walk():

        if type(node).__name__ in BLOCKED_NODES:

            return failure(
                "Blocked SQL operation: "
                f"{type(node).__name__}"
            )

    # Recursive CTEs are intentionally disabled.

    for with_node in tree.find_all(exp.With):

        if with_node.args.get("recursive"):

            return failure(
                "Recursive CTEs are not allowed."
            )

    # Step 5: Validate physical database tables.

    try:

        allowed_tables = get_tables()

        table_lookup = {
            table.casefold(): table
            for table in allowed_tables
        }

        referenced_tables = set()

        for scope in traverse_scope(tree):

            for _, source in scope.sources.items():

                if isinstance(source, exp.Table):

                    if source.catalog:

                        return failure(
                            "External database access "
                            "is not allowed."
                        )

                    if (
                        source.db
                        and source.db.casefold() != "main"
                    ):

                        return failure(
                            "Only the main database "
                            "is allowed."
                        )

                    table_name = source.name.casefold()

                    if table_name not in table_lookup:

                        return failure(
                            "Unknown or unauthorized "
                            f"table: {source.name}"
                        )

                    referenced_tables.add(
                        table_lookup[table_name]
                    )

        if not referenced_tables:

            return failure(
                "Query must reference an available "
                "analytics table."
            )

    except Exception as e:

        return failure(
            f"Table validation failed: {e}"
        )

    # Step 6: Normalize and limit the query.

    try:

        normalized_sql = tree.sql(
            dialect="sqlite",
            comments=False,
            unsupported_level=sqlglot.ErrorLevel.RAISE
        )

        safe_sql = (
            "SELECT * FROM (\n"
            + normalized_sql
            + "\n) AS validated_result\n"
            + f"LIMIT {MAX_RESULT_ROWS}"
        )

    except Exception as e:

        return failure(
            f"SQL normalization failed: {e}"
        )

    # Step 7: Compile without running the query.

    conn = None

    try:

        conn = get_readonly_connection()

        configure_security(
            conn,
            allowed_tables
        )

        conn.execute(
            "EXPLAIN QUERY PLAN " + safe_sql
        ).fetchall()

    except sqlite3.Error as e:

        return failure(
            f"Database validation failed: {e}"
        )

    except Exception as e:

        return failure(
            f"Validation error: {e}"
        )

    finally:

        if conn is not None:
            conn.close()

    return {
        "valid": True,
        "sql": safe_sql,
        "tables": sorted(referenced_tables),
        "message": (
            "SQL passed read-only, schema, "
            "authorization and compilation checks."
        ),
        "row_limit": MAX_RESULT_ROWS
    }