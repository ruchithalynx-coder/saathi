import os, html, re, secrets, time
from functools import wraps
import mysql.connector
from flask import Flask, jsonify, request, session, redirect, render_template, abort

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY") or secrets.token_hex(32)
app.config.update(SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_SECURE=bool(os.getenv("RENDER")))
MOODS = {"Good", "Okay", "Low", "Very low"}

def run(sql, args=()):
    cfg = dict(host=os.getenv("DB_HOST", "localhost"), port=int(os.getenv("DB_PORT", "3306")),
               user=os.getenv("DB_USER", "root"), password=os.getenv("DB_PASSWORD", ""), database="saathi")
    if os.getenv("DB_SSL_CA"):
        cfg.update(ssl_ca=os.getenv("DB_SSL_CA"), ssl_verify_cert=True)
    db = mysql.connector.connect(**cfg)
    try:
        cur = db.cursor()
        cur.execute(sql, args)
        rows = cur.fetchall() if cur.with_rows else []
        db.commit()
        return rows
    finally:
        db.close()

@app.get("/")
def home():
    return app.send_static_file("index.html")

@app.get("/api/helplines")
def helplines():
    rows = run("SELECT name, phone, info FROM helplines ORDER BY id")
    return jsonify([[html.escape(v) for v in r] for r in rows])

@app.post("/api/moods")
def add_mood():
    mood = (request.get_json(silent=True) or {}).get("mood")
    if mood not in MOODS:
        return jsonify(error="invalid mood"), 400
    run("INSERT INTO moods(mood) VALUES (%s)", (mood,))
    return jsonify(ok=True), 201

@app.get("/api/moods/stats")
def stats():
    return jsonify(dict(run("SELECT mood, COUNT(*) FROM moods GROUP BY mood")))

CRISIS = re.compile(r"suicid|kill (my ?self|me)|end (my|this) life|want to die|wanna die|self.?harm|hurt(ing)? my ?self|cut(ting)? my ?self|no reason to live|don.?t want to (live|be alive)|better off dead|can.?t go on|marna chahta|marna chahti|saayabeku", re.I)
CRISIS_REPLY = "I'm really glad you told me. Please talk to a person now.\nCall Tele-MANAS: 14416\nIn immediate danger: 112\nCan you ask someone nearby to stay with you?"
SYSTEM = """You are Saathi, a supportive AI listener for students in India. You are not a therapist and say so if asked.
Reply in under 80 words, warmly and plainly. Do not diagnose or advise on medicines.
Never give any information about methods of self-harm. If there is any sign of danger to the person or others,
ask them to call Tele-MANAS 14416 or 112 and to tell someone near them."""
hits = {}

@app.post("/api/chat")
def chat():
    ip = request.headers.get("X-Forwarded-For", request.remote_addr or "").split(",")[0]
    now = time.time()
    hits[ip] = [t for t in hits.get(ip, []) if now - t < 60] + [now]
    msgs = (request.get_json(silent=True) or {}).get("messages")
    if not isinstance(msgs, list) or not msgs:
        return jsonify(error="no message"), 400
    msgs = [m for m in msgs[-8:] if isinstance(m, dict)]
    if not msgs:
        return jsonify(error="no message"), 400
    if CRISIS.search(str(msgs[-1].get("text", ""))):
        return jsonify(reply=CRISIS_REPLY)
    if len(hits[ip]) > 10 or not os.getenv("GEMINI_API_KEY"):
        return jsonify(error="unavailable"), 503
    try:
        from google import genai
        convo = [{"role": "model" if m.get("role") == "model" else "user",
                  "parts": [{"text": str(m.get("text", ""))[:500]}]} for m in msgs]
        r = genai.Client().models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
            contents=convo, config={"system_instruction": SYSTEM})
        if not r.text:
            raise ValueError("empty reply")
        return jsonify(reply=r.text)
    except Exception as e:
        app.logger.warning("AI error: %s", type(e).__name__)
        return jsonify(error="unavailable"), 503

def admin_only(f):
    @wraps(f)
    def inner(*a, **k):
        if not session.get("admin"):
            return redirect("/admin")
        if request.form.get("csrf") != session.get("csrf"):
            abort(403)
        return f(*a, **k)
    return inner

@app.route("/admin", methods=["GET", "POST"])
def admin():
    error = ""
    if request.method == "POST":
        pw = os.getenv("ADMIN_PASSWORD", "")
        if pw and secrets.compare_digest(request.form.get("password", "").encode(), pw.encode()):
            session.update(admin=True, csrf=secrets.token_hex(16))
            return redirect("/admin")
        time.sleep(1)
        error = "Wrong password"
    if not session.get("admin"):
        return render_template("admin.html", logged=False, error=error)
    return render_template("admin.html", logged=True, csrf=session["csrf"],
        lines=run("SELECT id,name,phone,info,verified_on FROM helplines ORDER BY id"),
        moods=run("SELECT mood, COUNT(*) FROM moods GROUP BY mood"))

@app.post("/admin/add")
@admin_only
def admin_add():
    v = [request.form.get(k, "").strip() for k in ("name", "phone", "info")]
    if all(v):
        run("INSERT IGNORE INTO helplines(name,phone,info,verified_on) VALUES(%s,%s,%s,CURDATE())", v)
    return redirect("/admin")

@app.post("/admin/delete/<int:i>")
@admin_only
def admin_delete(i):
    run("DELETE FROM helplines WHERE id=%s", (i,))
    return redirect("/admin")

@app.post("/admin/logout")
@admin_only
def admin_logout():
    session.clear()
    return redirect("/admin")

if __name__ == "__main__":
    app.run(port=5000)
