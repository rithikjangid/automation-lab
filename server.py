"""Optional hosted API for the lab. Never expose the n8n editor."""
import json
import os
import re
import secrets
import sqlite3
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import HTMLResponse, FileResponse
import orders
import routing
import assistant

ROOT = Path(__file__).parent
app = FastAPI(title="Automation lab")
database = os.getenv("LAB_DB", "/tmp/rj-lab.sqlite3")
with sqlite3.connect(database) as db:
    db.execute("""CREATE TABLE IF NOT EXISTS records(
        visitor TEXT, reference TEXT, payload TEXT, result TEXT, created INTEGER,
        PRIMARY KEY(visitor, reference))""")
db.close()


def store(visitor, order):
    payload = json.dumps(order.model_dump(), sort_keys=True)
    now = int(time.time())
    db = sqlite3.connect(database, timeout=4)
    try:
        with db:
            db.execute("DELETE FROM records WHERE created < ?", (now - 3600,))
            row = db.execute("SELECT payload, result FROM records WHERE visitor=? AND reference=?",
                             (visitor, order.order_id)).fetchone()
            if row:
                if payload != row[0]:
                    raise HTTPException(409, "Order ID already exists with different details. Original kept.")
                return dict(json.loads(row[1]), duplicate=True)
            if db.execute("SELECT count(*) FROM records").fetchone()[0] >= 5000:
                raise HTTPException(429, "Sample order capacity reached.")
            result = orders.verify(order)
            db.execute("INSERT INTO records VALUES (?,?,?,?,?)",
                       (visitor, order.order_id, payload, json.dumps(result), now))
            return dict(result, duplicate=False)
    finally:
        db.close()


@app.post("/webhook/orders")
def order_api(order: orders.Order, request: Request, response: Response):
    visitor = request.cookies.get("lab_session", "")
    if not re.fullmatch("[0-9a-f]{48}", visitor):
        visitor = secrets.token_hex(24)
        response.set_cookie("lab_session", visitor, max_age=3600, secure=True,
                            httponly=True, samesite="lax")
    return store(visitor, order)


@app.post("/enquiries")
def route_api(data: routing.Enquiry):
    return routing.route(data.message)


@app.post("/ask")
def ask_api(data: assistant.Question):
    return assistant.answer(data.question)


@app.get("/", include_in_schema=False)
@app.get("/{name}", include_in_schema=False)
def page(name: str = "index.html"):
    if re.fullmatch(r"(orders|routing|assistant)\.(js|css)", name) or name in {"client.js", "lab.js", "lab.css", "shop.txt"} or name in {"orders-workflow.json", "routing-workflow.json", "assistant-workflow.json"}:
        return FileResponse(ROOT / name)
    if name not in {"index.html", "orders.html", "routing.html", "assistant.html"}:
        raise HTTPException(404)
    body = (ROOT / name).read_text(encoding="utf8").replace('data-engine="browser"', 'data-engine="server"')
    body = re.sub(r'(<(?:p|footer)[^>]*id="notice">).*?(?=</)', r'\1Use fictional data only. Sample orders expire after an hour or a server restart.', body)
    return HTMLResponse(body)
