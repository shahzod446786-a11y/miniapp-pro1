from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import time
import sqlite3
import hmac
import hashlib
from urllib.parse import parse_qsl

app = FastAPI()

# ================= DB =================
conn = sqlite3.connect("data.db", check_same_thread=False)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS ids (
    user_id INTEGER,
    id TEXT,
    time REAL
)
""")
conn.commit()

# ================= CONFIG =================
BOT_TOKEN = "8685139055:AAEioPXrMKmghpDtzogXnbgzSgOwMLlCtTQ"
SECRET = hashlib.sha256(BOT_TOKEN.encode()).digest()

VALID_USERS = set()
last_time = {}

COOLDOWN = 3600  # 1 soat

# ================= MODEL =================
class Data(BaseModel):
    user_id: int
    id: str


# ================= VERIFY =================
def verify(init_data: str):
    if not init_data:
        return False

    data = dict(parse_qsl(init_data))
    hash_ = data.pop("hash", None)

    check = "\n".join([f"{k}={v}" for k, v in sorted(data.items())])

    h = hmac.new(SECRET, check.encode(), hashlib.sha256).hexdigest()

    return h == hash_


# ================= FRONT =================
@app.get("/")
def home():
    return HTMLResponse(open("index.html", encoding="utf-8").read())


# ================= CHECK SUB =================
@app.post("/check_sub")
async def check_sub(request: Request):
    init_data = request.headers.get("X-Telegram-InitData")

    if not verify(init_data):
        return {"status": False}

    user = dict(parse_qsl(init_data))["user[id]"]
    VALID_USERS.add(user)

    return {"status": True}


# ================= SEND ID =================
@app.post("/send")
async def send(data: Data, request: Request):

    init_data = request.headers.get("X-Telegram-InitData")

    if not verify(init_data):
        return {"message": "❌ Fake user"}

    now = time.time()

    if data.user_id in last_time:
        if now - last_time[data.user_id] < COOLDOWN:
            return {"message": "⏳ 1 soatda 1 marta"}

    last_time[data.user_id] = now

    if str(data.user_id) not in VALID_USERS:
        return {"message": "❌ Not allowed"}

    cur.execute("INSERT INTO ids VALUES (?,?,?)",
                (data.user_id, data.id, now))
    conn.commit()

    return {"message": "✅ Qabul qilindi"}


# ================= ADMIN =================
@app.get("/admin")
async def admin():
    cur.execute("SELECT * FROM ids ORDER BY time DESC")
    rows = cur.fetchall()

    html = "<h2>📊 ADMIN PANEL</h2><hr>"

    for r in rows:
        html += f"<p>{r[0]} | {r[1]} | {r[2]}</p>"

    return HTMLResponse(html)