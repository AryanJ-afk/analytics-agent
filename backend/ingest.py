import re
from string import digits
import pandas as pd
from backend.db import admin_engine


def sanitize(s):
    s = s.lower()
    replaced_text = re.sub(r'[^a-zA-Z0-9]', '_', s)
    final_string = replaced_text.lstrip(digits)

    return final_string

def ingest_file(file):
    if not file.filename.lower().endswith(".csv"):
        return {"table": file.filename, "status": "error", "message": "Not a CSV file."}

    table_name = sanitize(file.filename[:-4])
    try:
        df = pd.read_csv(file.file)
        
        df.columns = [sanitize(c) for c in df.columns]

        df.to_sql(name=table_name, con=admin_engine, if_exists="replace", index=False)

        return {
            "table": table_name,
            "rows": len(df),
            "status": "success"
        }

    except Exception as e:
        return {
            "table": table_name,
            "status": "error",
            "message": str(e)
        }

def ingest_files(files):
    return [ingest_file(f) for f in files]