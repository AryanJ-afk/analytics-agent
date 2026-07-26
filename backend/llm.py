from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os
from pydantic import BaseModel, Field
from typing import Literal
from langchain_core.messages import SystemMessage, HumanMessage

load_dotenv()


class SQLResponse(BaseModel):
    sql: str = Field(description="SQL query corresponding to the English query made.")
    chart_type: Literal["bar", "line", "table"] = Field(description="The most appropriate visual for the SQL query result.")


llm = ChatOpenAI(model="gpt-5-nano").with_structured_output(SQLResponse)


def generate_sql(question, schema_text):
    system_message = SystemMessage(content="You are a read-only PostgreSQL SQL generation agent. Generate a PostgreSQL `SELECT` query that answers the user's question using only the provided database schema. Use only the listed tables and columns, and never invent tables, columns, relationships, or values. Do not generate DDL or DML statements, multiple statements, or a trailing semicolon. The SQL must contain no markdown, comments, or explanations. Choose `line` for time-series or trend data, `bar` for comparisons across categories or groups, and `table` for all other results. If the question cannot be answered solely from the provided schema, return `SELECT NULL` as the SQL.")
    human_message = HumanMessage(content="Schema: " + schema_text + "\n\nQuestion: " + question)


    response = llm.invoke([system_message, human_message])

    return response
