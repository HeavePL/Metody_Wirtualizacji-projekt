import os
import psycopg
from fastapi import FastAPI, HTTPException, Response
from models import WorkLog
from validation import validate
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

app = FastAPI(root_path="/api")
MAX_HOURS = 12.0
LOGS_COUNTER = Counter("logs_created", "Licznik utworzonych logów", ["alert"])
DELETE_COUNTER = Counter("logs_deleted", "Licznik usuniętych logów")

def get_db_connection():
    DB = os.environ["DATABASE_URL"]
    return psycopg.connect(DB)

@app.get("/health")
def health():
    with get_db_connection() as conn:
        conn.execute("SELECT 1")
    return {"status": "ok"}

@app.post("/log")
def create_log(log: WorkLog):
    try:
        log = validate(log)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    total_minutes = log.total_minutes()
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO work_logs (first_name, last_name, date, start_hour, end_hour, description) VALUES (%s, %s, %s, %s, %s, %s) RETURNING id",
                    (log.first_name, log.last_name, log.date, log.start_hour, log.end_hour, log.description))
                new_id = cur.fetchone()[0]
                if total_minutes > MAX_HOURS * 60:
                    message = f"Przekroczono próg {MAX_HOURS}h. Zarejestrowano {round(total_minutes / 60, 2)}h."
                    cur.execute("INSERT INTO alerts (work_log_id, message) VALUES (%s, %s)", (new_id, message))
                    LOGS_COUNTER.labels(alert="true").inc()
                else:
                    LOGS_COUNTER.labels(alert="false").inc()
        return {"id": new_id, "message": "Zapisano pomyślnie"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@app.get("/logs")
def get_logs():
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT id, first_name, last_name, date, start_hour, end_hour, description FROM work_logs ORDER BY date DESC, id DESC")
                rows = cur.fetchall()
        logs = []
        for row in rows:
            logs.append({"id": row[0], "first_name": row[1], "last_name": row[2], "date": row[3], "start_hour": row[4], "end_hour": row[5], "description": row[6]})
        return logs
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/log/{id}")
def get_log(id: int):
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT id, first_name, last_name, date, start_hour, end_hour, description FROM work_logs WHERE id = %s", (id,))
                row = cur.fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Log nie istnieje")
        return {"id": row[0], "first_name": row[1], "last_name": row[2], "date": row[3], "start_hour": row[4], "end_hour": row[5], "description": row[6]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/log/{id}")
def delete_log(id: int):
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM work_logs WHERE id = %s RETURNING id", (id,))
                deleted_id = cur.fetchone()
        if deleted_id is None:
            raise HTTPException(status_code=404, detail="Log nie istnieje")
        DELETE_COUNTER.inc()
        return {"id": deleted_id[0], "message": "Usunięto pomyślnie"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/metrics")
def metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)