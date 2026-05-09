from flask import Flask, render_template, request, jsonify
import sqlite3
import time

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect('busvision.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/data', methods=['GET'])
def get_all_data():
    conn = get_db()
    reg = [dict(r) for r in conn.execute("SELECT * FROM registry").fetchall()]
    logs = [dict(r) for r in conn.execute("SELECT * FROM logs ORDER BY timestamp DESC").fetchall()]
    conn.close()
    return jsonify({"registry": reg, "logs": logs})

@app.route('/api/entry', methods=['POST'])
def add_entry():
    data = request.json
    conn = get_db()
    c = conn.cursor()
    ts = int(time.time() * 1000)
    c.execute("INSERT INTO logs (busNo, route, time, method, status, timestamp) VALUES (?,?,?,?,?,?)",
        (data['busNo'], data.get('route',''), data['time'], data['method'], data['status'], ts))
    
    if data['status'] == 'MATCHED':
        c.execute("UPDATE registry SET status='Arrived' WHERE busNo=?", (data['busNo'],))
        
    conn.commit()
    conn.close()
    return jsonify({"success": True})

@app.route('/api/bus', methods=['POST'])
def add_bus():
    data = request.json
    conn = get_db()
    try:
        conn.execute("INSERT INTO registry (busNo, route, driver, cap, status) VALUES (?,?,?,?,?)",
            (data['busNo'], data.get('route',''), data.get('driver',''), data.get('cap', 40), 'Pending'))
        conn.commit()
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/bus/<busNo>', methods=['DELETE'])
def remove_bus(busNo):
    conn = get_db()
    conn.execute("DELETE FROM registry WHERE busNo=?", (busNo,))
    conn.commit()
    return jsonify({"success": True})

@app.route('/api/logs', methods=['DELETE'])
def clear_logs():
    conn = get_db()
    conn.execute("DELETE FROM logs")
    conn.execute("UPDATE registry SET status='Pending'")
    conn.commit()
    return jsonify({"success": True})

if __name__ == '__main__':
    app.run(port=5005, host='0.0.0.0')
