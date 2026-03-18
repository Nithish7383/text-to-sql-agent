import sqlite3
import logging
from langchain.tools import Tool
from src.database import get_db_path

logger = logging.getLogger(__name__)


def execute_sql(query: str) -> str:
    """
    Executes a SQL SELECT query against the SQLite database.
    Returns results as a formatted string.
    Blocks any non-SELECT queries for safety.
    """
    query = query.strip()

    first_word = query.split()[0].upper() if query else ""
    if first_word not in ("SELECT", "WITH"):
        return "ERROR: Only SELECT queries are allowed. No INSERT, UPDATE, DELETE, or DROP."

    try:
        conn = sqlite3.connect(get_db_path())
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            return "Query executed successfully but returned no results."

        columns = rows[0].keys()
        header = " | ".join(columns)
        separator = "-" * len(header)
        result_lines = [header, separator]
        for row in rows[:20]:
            result_lines.append(" | ".join(str(row[col]) for col in columns))

        total = len(rows)
        result_lines.append(f"\n({total} row{'s' if total != 1 else ''} returned)")
        return "\n".join(result_lines)

    except sqlite3.Error as e:
        logger.error(f"SQL error: {e} | Query: {query}")
        return f"SQL ERROR: {str(e)}"
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return f"ERROR: {str(e)}"


def get_schema(dummy_input: str = "") -> str:
    """
    Returns the full database schema so the LLM knows
    what tables and columns are available.
    """
    try:
        conn = sqlite3.connect(get_db_path())
        cursor = conn.cursor()

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()

        schema_parts = []
        for (table_name,) in tables:
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            col_lines = [f"  - {col[1]} ({col[2]})" for col in columns]

            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]

            schema_parts.append(
                f"Table: {table_name} ({count} rows)\n" + "\n".join(col_lines)
            )

        conn.close()
        return "\n\n".join(schema_parts)

    except Exception as e:
        return f"ERROR fetching schema: {str(e)}"


def build_tools() -> list:
    """
    Returns the list of tools the SQL agent can use:
    1. get_schema  - inspect database structure (call ONCE only)
    2. execute_sql - run SELECT queries
    """
    tools = [
        Tool(
            name="get_schema",
            func=get_schema,
            description=(
                "Call this ONCE and ONLY ONCE at the start of each question. "
                "Returns table names, column names, and row counts. "
                "After calling this, immediately call execute_sql. Never call get_schema twice."
            ),
        ),
        Tool(
            name="execute_sql",
            func=execute_sql,
            description=(
                "Executes a SQLite SELECT query and returns the results. "
                "Input must be a valid SQLite SQL query string. "
                "Only SELECT queries are allowed. "
                "Call get_schema first to know the correct table and column names."
            ),
        ),
    ]
    return tools