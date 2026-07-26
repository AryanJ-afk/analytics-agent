# NL Analytics

Upload CSVs, ask questions in plain English, get SQL, a table, and a chart back.

A single-user natural-language analytics tool. CSVs are ingested into PostgreSQL, the live schema is fed to an LLM which generates a `SELECT` query, and the query is executed under a read-only database role before results are returned to a React frontend.

![screenshot](docs/screenshot.png)

---

## Stack

| Layer | Tech |
|---|---|
| Frontend | React (Vite), Recharts |
| Backend | FastAPI, SQLAlchemy, pandas |
| Database | PostgreSQL |
| LLM | OpenAI `gpt-5-nano` via LangChain structured output |

---

## Setup

### 1. Database

```sql
CREATE DATABASE analytics;
```

The read-only role and all grants are created automatically on application startup — no manual role setup needed.

### 2. Environment

Create `.env` in the project root:

```
ADMIN_DB_URL=postgresql+psycopg2://postgres:<password>@localhost:5432/analytics
READONLY_DB_URL=postgresql+psycopg2://insights_ro:<password>@localhost:5432/analytics
READONLY_USER=insights_ro
READONLY_PASSWORD=<password>
OPENAI_API_KEY=<key>
```

`READONLY_PASSWORD` must match the password in `READONLY_DB_URL` — the role is created with it on first boot.

### 3. Backend

```bash
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

Run from the project root, not from `backend/`. API docs at `http://localhost:8000/docs`.

### 4. Frontend

```bash
cd frontend
npm install
npm run dev
```

Opens on `http://localhost:5173`.

---

## Architecture

```
routes.py      thin HTTP layer — parse request, call one function, return
  ├── ingest.py    CSV → pandas → Postgres table
  ├── schema.py    information_schema → structured dict + prompt text
  ├── query.py     validate → execute read-only → shape response
  │     └── llm.py     question + schema → SQL + chart type
  └── db.py        engines, role bootstrap, schema reset
```

Logic modules have no FastAPI imports, so they are testable without running a server.

**Schema grounding.** `schema.py` produces two shapes from the same source: a nested dict for the UI sidebar, and a compact one-line-per-table string for the prompt. Introspection runs against the live database on every query, so the LLM never sees a stale schema.

**Chart selection.** The LLM returns `chart_type` alongside the SQL in a single structured-output call — it already knows whether a result is a time series or a category comparison, so no separate heuristic is needed.

---

## Security model

LLM-generated SQL is untrusted input. Three layers, in order of importance:

**1. Read-only database role (the actual boundary).**
Generated SQL executes on a separate connection authenticated as a role holding only `CONNECT`, `USAGE`, and `SELECT`. Uploads and resets use a separate admin connection. Even a successful prompt injection cannot write, drop, or escalate as the privilege simply does not exist on that connection.

**2. Statement validation (defense in depth).**
Queries must begin with `SELECT` and may not contain `;`, which blocks stacked statements.

**3. Result and time bounds.**
Every query is wrapped in `SELECT * FROM (<generated>) AS _sub LIMIT 500`, and the read-only connection sets `statement_timeout=10s`, so a runaway query cannot hang the app.

Grants are re-applied after every schema reset and every upload, since `DROP SCHEMA` discards them and `ALTER DEFAULT PRIVILEGES` only covers tables created by the granting role.

---

## API

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/upload` | Multipart CSVs → tables. Returns per-file results and the new schema. |
| `GET` | `/schema` | Current tables and columns. |
| `POST` | `/query` | `{"question": "..."}` → SQL, chart type, columns, rows. |
| `POST` | `/reset` | Drops all tables and re-applies grants. |
| `GET` | `/health` | Liveness check. |

Uploads are per-file fault tolerant: one malformed CSV returns an error entry rather than failing the batch.

```bash
curl -F "files=@data.csv" http://localhost:8000/upload
curl -X POST http://localhost:8000/query -H "Content-Type: application/json" -d '{"question": "total sales per store"}'
curl -X POST http://localhost:8000/reset
```

---

## Known limitations

- **Type inference.** Table types come from pandas, so date columns land as `text`. Time-series queries sort lexically, which is correct for ISO dates and wrong for other formats.
- **No retry on failed SQL.** If the model references a column that does not exist, the database error is surfaced to the user rather than fed back for a second attempt.
- **Result ordering is not guaranteed** unless the question asks for it, the model does not always emit `ORDER BY`.
- **Single user, no auth.** All uploads share one schema; `/reset` clears everything.
- **Re-uploading a file replaces its table** (`if_exists="replace"`) rather than appending.

## Future work

- Retry loop feeding execution errors back to the model
- LLM-generated table and column descriptions for cryptic schemas
- Explicit type inference on upload, with a user-facing type override
- Query history and result caching
- Dockerfile and compose setup, EC2 deployment