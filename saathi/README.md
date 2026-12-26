# Saathi: mental health support
Stack: HTML/CSS/JS, Python (Flask), MySQL, Java (JDBC admin tool).

## Run
1. `mysql -u root -p < schema.sql` (run once)
2. Set your MySQL password. PowerShell: `$env:DB_PASSWORD="yourpassword"`  Mac/Linux: `export DB_PASSWORD=yourpassword`
3. `pip install -r requirements.txt`
4. `python app.py`, then open http://localhost:5000

## Java admin tool
Download MySQL Connector/J, put the jar in `admin/` as `mysql-connector-j.jar`, set DB_PASSWORD in that terminal, then:
    cd admin
    javac Admin.java
    java -cp ".;mysql-connector-j.jar" Admin     (Mac/Linux: use : instead of ;)

## API
GET /api/helplines, POST /api/moods {"mood":"Low"}, GET /api/moods/stats

## Admin panel and AI chat
Set these before `python app.py`: ADMIN_PASSWORD (your choice) and GEMINI_API_KEY (from Google AI Studio).
Admin panel: http://localhost:5000/admin
Never put keys or passwords in the code or on GitHub. Without a key, the chat uses the built-in replies.

## Host online (Render + TiDB Cloud free tiers)
1. In TiDB Cloud, create a Starter instance. Run schema.sql in its SQL editor. Note the host, port, user and password.
2. Push this folder to a GitHub repository.
3. In Render, create a Web Service from that repository.
   Build: `pip install -r requirements.txt`   Start: `gunicorn app:app`
4. Add environment variables: DB_HOST, DB_PORT, DB_USER, DB_PASSWORD,
   DB_SSL_CA=/etc/ssl/certs/ca-certificates.crt, ADMIN_PASSWORD, SECRET_KEY (long random text), GEMINI_API_KEY
5. Open your onrender.com link. A free service sleeps when idle, so open it a few minutes before the demo.
