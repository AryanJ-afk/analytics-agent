from backend.db import admin_engine
from sqlalchemy import text

def get_schema():
    tables = {}

    with admin_engine.connect() as conn:
        result = conn.execute(text("""
                                SELECT
                                    table_name,
                                    column_name,
                                    data_type
                                FROM information_schema.columns
                                WHERE table_schema = 'public'
                                ORDER BY table_name, ordinal_position;"""))
        
        for row in result:
            tables.setdefault(row[0], {"name": row[0], "columns": []})["columns"].append({"name": row[1], "type": row[2]})

    formatted_output = {"tables": list(tables.values())}

    return formatted_output


def schema_to_prompt():

    formatted_output = get_schema()
    prompt = ""

    for table in formatted_output["tables"]:
        prompt += table["name"] + "("
        for cols in table["columns"]:
            prompt += cols["name"] + " " + cols["type"] + ", "
        prompt = prompt[:-2] + ")\n"

    return prompt