from decimal import Decimal
from datetime import date, datetime
from sqlalchemy import text
from backend.schema import schema_to_prompt
from backend.llm import generate_sql
from backend.db import readonly_engine


def is_safe(sql):
    s = sql.strip().rstrip(";").strip()
    if not s.lower().startswith("select"):
        return False
    if ";" in s:
        return False
    return True


def clean(v):
    if isinstance(v, Decimal):
        return float(v)
    if isinstance(v, (date, datetime)):
        return v.isoformat()
    return v


def run_query(question):
    schema_text = schema_to_prompt()

    if not schema_text:
        return {"query": question, "status": "error", "message": "Upload data first."}

    result = generate_sql(question, schema_text)
    sql = result.sql.strip().rstrip(";").strip()

    if not is_safe(sql):
        return {"query": question, "status": "error", "sql": sql,
                "message": "Generated query was rejected."}

    wrapped = f"SELECT * FROM ({sql}) AS _sub LIMIT 500"

    try:
        with readonly_engine.connect() as conn:
            query_result = conn.execute(text(wrapped))
            columns = list(query_result.keys())
            rows = [[clean(v) for v in row] for row in query_result.fetchall()]
    except Exception as e:
        return {"query": question, "status": "error", "sql": sql, "message": str(e)}

    return {
        "query": question,
        "status": "success",
        "sql": sql,
        "chart_type": result.chart_type,
        "columns": columns,
        "rows": rows,
    }