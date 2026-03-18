import os
import sqlite3
import logging
from langchain_groq import ChatGroq
from langchain.schema import HumanMessage, SystemMessage
from src.database import get_db_path, get_schema_info

logger = logging.getLogger(__name__)

GROQ_MODEL  = "llama-3.1-8b-instant"
TEMPERATURE = 0.0


def get_llm():
    groq_api_key = os.getenv("GROQ_API_KEY")
    if not groq_api_key:
        raise EnvironmentError(
            "GROQ_API_KEY is not set. Please add it to your .env file."
        )
    return ChatGroq(
        api_key=groq_api_key,
        model_name=GROQ_MODEL,
        temperature=TEMPERATURE,
        streaming=False,
    )


def generate_sql(question: str, schema: str, llm) -> str:
    """
    Step 1 — LLM call 1:
    Given the schema and user question, generate a SQL SELECT query.
    """
    system = f"""You are an expert SQLite SQL writer.

Database schema:
{schema}

Rules:
- Write only a single valid SQLite SELECT query.
- Do NOT include any explanation, markdown, or code fences.
- Output ONLY the raw SQL query and nothing else.
- Never use INSERT, UPDATE, DELETE or DROP.
- Always use correct column names from the schema above.
- Limit results to 20 rows unless asked for more.
"""
    messages = [
        SystemMessage(content=system),
        HumanMessage(content=f"Write a SQL query to answer: {question}")
    ]
    response = llm.invoke(messages)
    sql = response.content.strip()
    # Strip markdown code fences if LLM added them anyway
    sql = sql.replace("```sql", "").replace("```", "").strip()
    return sql


def execute_sql(sql: str) -> tuple[list, list]:
    """
    Step 2 — Execute the SQL query.
    Returns (rows, columns).
    """
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(sql)
    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description] if cursor.description else []
    conn.close()
    return [dict(row) for row in rows[:20]], columns


def explain_results(question: str, sql: str, results: list, llm) -> str:
    """
    Step 3 — LLM call 2:
    Explain the SQL results in plain English.
    """
    system = """You are a helpful data analyst.
Given a user question, the SQL query used, and the results,
explain the answer clearly in plain English.
Be concise and direct. Use bullet points if there are multiple items.
Always mention key numbers and names from the results.
"""
    results_text = str(results[:20]) if results else "No results found."
    messages = [
        SystemMessage(content=system),
        HumanMessage(content=f"""
Question: {question}

SQL used:
{sql}

Results:
{results_text}

Explain the answer in plain English.
""")
    ]
    response = llm.invoke(messages)
    return response.content.strip()


def run_pipeline(question: str) -> dict:
    """
    Full pipeline:
    Question → Generate SQL → Execute SQL → Explain Results
    Returns dict with sql, results, columns, answer, error
    """
    llm = get_llm()
    schema = get_schema_info()

    # Step 1 — Generate SQL
    try:
        sql = generate_sql(question, schema, llm)
    except Exception as e:
        return {"error": f"Failed to generate SQL: {str(e)}"}

    # Step 2 — Execute SQL
    try:
        results, columns = execute_sql(sql)
    except Exception as e:
        return {"error": f"SQL Error: {str(e)}", "sql": sql}

    # Step 3 — Explain results
    try:
        answer = explain_results(question, sql, results, llm)
    except Exception as e:
        answer = "Could not generate explanation."

    return {
        "sql": sql,
        "results": results,
        "columns": columns,
        "answer": answer,
        "error": None,
    }