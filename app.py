# app.py

from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from config import DB_CONFIG, SECRET_KEY

app = Flask(__name__)
app.secret_key = SECRET_KEY
CORS(app)   # allows frontend to call API without CORS error


# ---------- DB CONNECTION ----------
def get_db():
    return mysql.connector.connect(**DB_CONFIG)


# ---------- GET ALL EVENTS ----------
@app.route('/api/events', methods=['GET'])
def get_events():
    conn = get_db()
    cur = conn.cursor(dictionary=True)

    cur.execute("SELECT * FROM events ORDER BY event_date")
    rows = cur.fetchall()

    cur.close()
    conn.close()

    return jsonify(rows)


# ---------- GET SINGLE EVENT ----------
@app.route('/api/event/<int:event_id>', methods=['GET'])
def get_event(event_id):
    conn = get_db()
    cur = conn.cursor(dictionary=True)

    cur.execute("SELECT * FROM events WHERE event_id=%s", (event_id,))
    row = cur.fetchone()

    cur.close()
    conn.close()

    if not row:
        return jsonify({"error": "Event not found"}), 404

    return jsonify(row)


# ---------- STUDENT REGISTRATION ----------
@app.route('/api/register', methods=['POST'])
def register_student():
    data = request.get_json()

    required = ['event_id', 'student_name', 'roll_no', 'email']
    for field in required:
        if field not in data or data[field] == "":
            return jsonify({"success": False, "error": f"Missing field: {field}"}), 400

    conn = get_db()
    cur = conn.cursor()

    query = """
        INSERT INTO registrations (event_id, student_name, roll_no, dept, email, phone)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    values = (
        data['event_id'],
        data['student_name'],
        data['roll_no'],
        data.get('dept', ''),
        data['email'],
        data.get('phone', '')
    )

    cur.execute(query, values)
    conn.commit()

    cur.close()
    conn.close()

    return jsonify({"success": True, "message": "Registration successful"})


# ---------- ADMIN LOGIN ----------
@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    data = request.get_json()

    username = data.get("username")
    password = data.get("password")

    conn = get_db()
    cur = conn.cursor(dictionary=True)

    cur.execute("SELECT * FROM admin WHERE username=%s AND password=%s", (username, password))
    admin = cur.fetchone()

    cur.close()
    conn.close()

    if admin:
        return jsonify({"success": True})
    else:
        return jsonify({"success": False, "error": "Invalid username or password"}), 401


# ---------- ADMIN - ADD EVENT ----------
@app.route('/api/admin/add-event', methods=['POST'])
def add_event():
    data = request.get_json()

    conn = get_db()
    cur = conn.cursor()

    query = """
        INSERT INTO events (event_name, event_date, event_time, venue, description)
        VALUES (%s, %s, %s, %s, %s)
    """
    cur.execute(query, (
        data.get('event_name'),
        data.get('event_date'),
        data.get('event_time'),
        data.get('venue'),
        data.get('description')
    ))
    conn.commit()

    cur.close()
    conn.close()

    return jsonify({"success": True, "message": "Event added"})


# ---------- ADMIN - VIEW REGISTRATIONS ----------
@app.route('/api/admin/registrations', methods=['GET'])
def get_all_registrations():
    event_id = request.args.get('event_id')

    conn = get_db()
    cur = conn.cursor(dictionary=True)

    query = """
        SELECT r.reg_id, r.student_name, r.roll_no, r.dept, r.email, r.phone,
               e.event_name, e.event_date
        FROM registrations r
        JOIN events e ON r.event_id = e.event_id
    """

    params = []

    if event_id:
        query += " WHERE r.event_id=%s"
        params.append(event_id)

    cur.execute(query, params)
    rows = cur.fetchall()

    cur.close()
    conn.close()

    return jsonify(rows)


# ---------- START SERVER ----------
if __name__ == '__main__':
    app.run(port=5000, debug=True)
