import os
import sqlite3

# 1. Build SQLite DB
def init_db():
    conn = sqlite3.connect('busvision.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS registry (
            busNo TEXT PRIMARY KEY,
            route TEXT, driver TEXT, cap INTEGER, status TEXT
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            busNo TEXT, route TEXT, time TEXT, method TEXT, status TEXT,
            timestamp INTEGER
        )
    ''')
    
    # Preload sample real data
    c.execute("SELECT count(*) FROM registry")
    if c.fetchone()[0] == 0:
        seed = [
            ("TN01AB1234", "Chennai Central to Tambaram", "Murugan", 40, "Pending"),
            ("TN44CD5678", "Koyambedu to Guindy", "Karthik", 45, "Pending"),
            ("TN22EF9012", "Anna Nagar to Velachery", "Ramesh", 50, "Pending"),
            ("TN33GH3456", "Perambur to Chromepet", "Suresh", 40, "Pending"),
            ("TN55IJ7890", "Adyar to Sholinganallur", "Prakash", 60, "Pending")
        ]
        c.executemany("INSERT INTO registry VALUES (?,?,?,?,?)", seed)
    
    conn.commit()
    conn.close()

init_db()

# 2. Write Flask Application
flask_app = """from flask import Flask, render_template, request, jsonify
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
"""

with open('app.py', 'w') as f:
    f.write(flask_app)

# 3. Create Templates folder and generate the frontend with fetch API integration
os.makedirs('templates', exist_ok=True)
with open('templates/index.html', 'w', encoding='utf-8') as f:
    f.write(r'''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>BusVision Cloud</title>
    <link href="https://fonts.googleapis.com/css2?family=Space+Mono:ital,wght@0,400;0,700;1,400&family=Syne:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg: #0a0c10; --surface: #111318; --surface2: #181b22; --border: #1f2330;
            --accent: #00e5a0; --accent-glow: rgba(0, 229, 160, 0.2); --accent2: #0062ff;
            --warn: #ff6b35; --text: #e8eaf0; --muted: #5a6070;
            --grid: rgba(0, 229, 160, 0.05); --glass: rgba(10, 12, 16, 0.85); --oled-bg: #031008;
            --oled-text: #00ff66; --shadow-sm: 0 4px 12px rgba(0,0,0,0.4);
        }
        body.light-mode {
            --bg: #f5f7fa; --surface: #ffffff; --surface2: #e9ecef; --border: #dee2e6;
            --accent: #00b377; --accent-glow: rgba(0, 179, 119, 0.2); --accent2: #0056e0;
            --warn: #e8551f; --text: #1a1d24; --muted: #6c757d; --grid: rgba(0, 0, 0, 0.05);
            --glass: rgba(255, 255, 255, 0.85); --oled-bg: #e6f7ec; --oled-text: #00b377;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: 'Syne', sans-serif; background-color: var(--bg); color: var(--text); min-height: 100vh; overflow-x: hidden; transition: background-color 0.3s, color 0.3s; }
        body::before { content: ''; position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: linear-gradient(var(--grid) 1px, transparent 1px), linear-gradient(90deg, var(--grid) 1px, transparent 1px); background-size: 30px 30px; z-index: -1; pointer-events: none; }
        h1, h2, h3 { font-weight: 700; margin-bottom: 20px; }
        .mono-text { font-family: 'Space Mono', monospace; }
        ::-webkit-scrollbar { width: 8px; height: 8px; }
        ::-webkit-scrollbar-track { background: var(--surface); border-radius: 4px; }
        ::-webkit-scrollbar-thumb { background: var(--border); border-radius: 4px; }
        
        .navbar { position: sticky; top: 0; z-index: 100; backdrop-filter: blur(10px); background: var(--glass); padding: 15px 30px; display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid var(--border); }
        .logo { font-weight: 800; font-size: 1.4rem; letter-spacing: 2px; }
        .tabs { display: flex; gap: 10px; }
        .tab-btn { background: transparent; border: none; color: var(--muted); font-weight: 600; font-size: 1rem; padding: 10px 15px; cursor: pointer; border-bottom: 2px solid transparent; transition: all 0.2s; font-family: inherit; }
        .tab-btn.active, .tab-btn:hover { color: var(--text); } .tab-btn.active { border-bottom: 2px solid var(--accent); }
        .nav-right { display: flex; align-items: center; gap: 20px; }
        .status-badge { background: rgba(0, 229, 160, 0.1); color: var(--accent); padding: 5px 12px; border-radius: 20px; font-size: 0.85rem; font-weight: 700; display: flex; align-items: center; gap: 8px; border: 1px solid var(--accent-glow); }
        .pulse { width: 8px; height: 8px; background: var(--accent); border-radius: 50%; animation: pulseAnim 1.5s infinite; }
        @keyframes pulseAnim { 0% { box-shadow: 0 0 0 0 var(--accent-glow); } 70% { box-shadow: 0 0 0 6px transparent; } 100% { box-shadow: 0 0 0 0 transparent; } }
        .theme-btn { background: var(--surface2); border: 1px solid var(--border); color: var(--text); padding: 8px 12px; border-radius: 6px; cursor: pointer; }

        .page { display: none; animation: pageIn 0.4s ease-out forwards; padding: 30px; } .page.active { display: block; }
        @keyframes pageIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }

        .card { background: var(--surface2); border: 1px solid var(--border); border-radius: 8px; padding: 20px; }
        .btn { padding: 10px 20px; border-radius: 4px; font-weight: 600; font-family: inherit; cursor: pointer; border: none; font-size: 0.95rem; }
        .btn-primary { background: var(--accent); color: #0a0c10; } .btn-outline { background: transparent; border: 1px solid var(--border); color: var(--text); }
        
        .stats-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1.5rem; margin-bottom: 20px; }
        .stat-card { background: var(--surface); border: 1px solid var(--border); border-top: 4px solid; border-radius: 8px; padding: 20px; position: relative; overflow: hidden; }
        .stat-title { color: var(--muted); font-size: 0.95rem; font-weight: 600; margin-bottom: 10px; }
        .stat-value { font-size: 2.5rem; font-weight: 700; }
        .sparkline { position: absolute; bottom: 0; right: 0; width: 50%; height: 40px; opacity: 0.5; }

        .dash-grid { display: grid; grid-template-columns: 1.2fr 1fr; gap: 1.5rem; margin-bottom: 20px; }
        .feed-card { height: 430px; overflow-y: auto; padding: 0; display:flex; flex-direction: column;}
        .feed-card h2 { padding: 20px; margin: 0; border-bottom: 1px solid var(--border); position: sticky; top: 0; background: var(--surface2); }
        .feed-list { padding: 20px; }
        .feed-item { display: flex; align-items: center; padding: 12px; border-bottom: 1px dashed var(--border); gap: 15px; animation: slideIn 0.4s ease-out; }
        @keyframes slideIn { from { opacity: 0; transform: translateX(-20px); } to { opacity: 1; transform: translateX(0); } }
        .feed-badge { color: #fff; width: 44px; height: 44px; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-weight: 700; font-family: 'Space Mono', monospace; font-size: 0.9rem;}
        
        .dash-right { display: flex; flex-direction: column; gap: 1.5rem; height: 430px; }
        .oled-panel { flex: 1; background: var(--oled-bg); border: 2px solid var(--border); display: flex; align-items: center; padding: 20px; box-shadow: inset 0 0 20px rgba(0,0,0,0.5); }
        .oled-content { font-family: 'Space Mono', monospace; color: var(--oled-text); font-size: 1.1rem; line-height: 1.5; white-space: pre-wrap; }
        
        .chart-card { flex: 1.5; display: flex; flex-direction: column; }
        .bar-chart { flex: 1; display: flex; align-items: flex-end; gap: 10px; margin-top: 10px; border-bottom: 1px solid var(--border); padding-bottom: 5px; }
        .bar { flex: 1; background: var(--accent2); border-radius: 4px 4px 0 0; position: relative; opacity: 0.8; transition: 0.5s; }
        .bar span { position: absolute; bottom: -20px; left: 50%; transform: translateX(-50%); font-size: 0.75rem; color: var(--muted); font-family: monospace; }
        
        .actions-row { display: flex; gap: 15px; } .actions-row .btn { padding: 15px; font-size: 1.1rem; }

        .search-bar { display: flex; justify-content: space-between; margin-bottom: 15px; }
        .search-input { background: var(--surface2); border: 1px solid var(--border); color: var(--text); padding: 10px 15px; border-radius: 4px; width: 320px; font-family: inherit; font-size: 0.95rem; }
        .search-input:focus { outline: none; border-color: var(--accent); }
        .table-container { overflow-x: auto; background: var(--surface); border: 1px solid var(--border); border-radius: 8px; }
        table { width: 100%; border-collapse: collapse; text-align: left; }
        th, td { padding: 15px; border-bottom: 1px solid var(--border); font-size: 0.95rem;}
        th { background: var(--surface2); color: var(--muted); font-weight: 600; text-transform: uppercase; font-size: 0.85rem;}
        .badge { padding: 5px 10px; border-radius: 20px; font-size: 0.75rem; font-weight: 700; font-family: 'Space Mono', monospace; }
        .badge-green { background: rgba(0, 229, 160, 0.1); color: var(--accent); }
        .badge-grey { background: rgba(90, 96, 112, 0.1); color: var(--muted); }
        .badge-red { background: rgba(255, 107, 53, 0.1); color: var(--warn); }
        .badge-blue { background: rgba(0, 98, 255, 0.1); color: var(--accent2); }

        .modal-overlay { position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.7); backdrop-filter: blur(4px); z-index: 2000; display: none; align-items: center; justify-content: center; }
        .modal { width: 420px; background: var(--surface); padding: 25px; border-radius: 8px; border: 1px solid var(--border); }
        .form-group { display: flex; flex-direction: column; gap: 8px; margin-bottom: 15px; }
        .form-group label { color: var(--muted); font-size: 0.9rem; font-weight: 600;}
        .form-group input { background: var(--surface2); border: 1px solid var(--border); color: var(--text); padding: 12px; border-radius: 4px; font-family: inherit; }

        .toast-stack { position: fixed; bottom: 20px; right: 20px; display: flex; flex-direction: column; gap: 10px; z-index: 1000; pointer-events: none;}
        .toast { background: var(--surface2); color: var(--text); padding: 15px 20px; border-radius: 6px; box-shadow: var(--shadow-sm); animation: slideInRight 0.3s ease; }
        @keyframes slideInRight { from { opacity: 0; transform: translateX(100%); } to { opacity: 1; transform: translateX(0); } }
        @keyframes slideOut { from { opacity: 1; transform: translateX(0); } to { opacity: 0; transform: translateX(120%); } }
        
        .cam-panel { background: #000; height: 350px; position: relative; border: 1px solid var(--border); border-radius: 8px; display:flex; flex-direction: column; align-items:center; justify-content:flex-end; padding:20px; overflow: hidden; }
        .cam-panel.processing { opacity: 0.5; }
        .cam-scanline { position: absolute; left: 0; width: 100%; height: 4px; background: var(--accent); display: none; box-shadow: 0 0 15px var(--accent); animation: scan 1.5s linear infinite; z-index: 10;}
        @keyframes scan { 0% { top: 0%; opacity: 0; } 50% { opacity: 1; } 100% { top: 100%; opacity: 0; } }
        
        /* Loader Overlay */
        .loader-overlay { position: fixed; top: 0; left:0; width: 100%; height: 100%; background: var(--bg); display: flex; align-items: center; justify-content: center; z-index: 9999; color: var(--accent); font-family: monospace; font-size: 1.5rem; transition: opacity 0.5s; }
    </style>
</head>
<body>
    <div class="loader-overlay" id="global-loader">Connecting to Database...</div>

    <nav class="navbar">
        <div class="logo">BUS<span style="color:var(--accent)">●</span>VISION</div>
        <div class="tabs">
            <button class="tab-btn active" onclick="switchPage('dashboard')">Dashboard</button>
            <button class="tab-btn" onclick="switchPage('ocr')">OCR Engine</button>
            <button class="tab-btn" onclick="switchPage('registry')">Bus Registry</button>
            <button class="tab-btn" onclick="switchPage('log')">Entry Log</button>
        </div>
        <div class="nav-right">
            <div class="status-badge"><span class="pulse"></span> LIVE DB</div>
            <button class="theme-btn" onclick="toggleTheme()">🌓</button>
        </div>
    </nav>

    <main>
        <!-- DASHBOARD -->
        <div id="page-dashboard" class="page active">
            <div class="stats-row">
                <div class="stat-card" style="border-top-color: var(--accent)"><div class="stat-title">Total Entries</div><div class="stat-value" id="stat-entries">0</div></div>
                <div class="stat-card" style="border-top-color: var(--accent2)"><div class="stat-title">Buses Arrived</div><div class="stat-value" id="stat-arrived">0</div></div>
                <div class="stat-card" style="border-top-color: var(--warn)"><div class="stat-title">Unknown Vehicles</div><div class="stat-value" id="stat-unknown">0</div></div>
                <div class="stat-card" style="border-top-color: var(--muted)"><div class="stat-title">System Uptime</div><div class="stat-value mono-text" id="stat-uptime">00:00:00</div></div>
            </div>

            <div class="dash-grid">
                <div class="card feed-card">
                    <h2>Live Entry Feed</h2>
                    <div class="feed-list" id="feed-list"></div>
                </div>
                <div class="dash-right">
                    <div class="card oled-panel">
                        <div class="oled-content" id="oled-content">-- DB SYNC OK --</div>
                    </div>
                    <div class="card chart-card">
                        <h2>Hourly Traffic</h2>
                        <div class="bar-chart" id="bar-chart"></div>
                    </div>
                </div>
            </div>
            
            <div class="actions-row">
                <button class="btn btn-primary" style="flex: 2" onclick="simulateEntry()">● SIMULATE ENTRY</button>
                <button class="btn btn-outline" style="flex: 1" id="auto-sim-btn" onclick="toggleAutoSim()">Auto-Simulate: OFF</button>
            </div>
        </div>

        <!-- OCR -->
        <div id="page-ocr" class="page">
            <h2 style="margin-bottom: 20px;">ANPR Pipeline</h2>
            <div class="ocr-grid" style="display:grid; grid-template-columns: 1fr 1fr; gap:20px;">
                <div class="card cam-panel" id="cam-panel">
                    <div class="cam-scanline" id="cam-scanline"></div>
                    <input type="file" id="ocr-upload" style="display:none" onchange="runOcr()">
                    <label for="ocr-upload" class="btn btn-outline" style="background:var(--surface); color:var(--text); margin-bottom:20px;">Upload Image</label>
                    <div style="position:absolute; top:20px; left:20px; color:var(--warn); font-family:monospace; font-weight:700;">● SCANNING</div>
                </div>
                <div>
                     <div class="card" style="display:flex; flex-direction:column; gap:15px; margin-bottom:20px;">
                        <h3 style="margin-bottom: 0;">Cloud Pipeline processing</h3>
                        <div id="s1">⬜ Frame Capture</div>
                        <div id="s2">⬜ Processing</div>
                        <div id="s3">⬜ Cloud Match</div>
                     </div>
                     <div class="card" id="ocr-result" style="display:none; text-align:center;">
                         <h2 id="ocr-res-plate" class="mono-text"></h2>
                         <p id="ocr-res-status" style="font-weight:700; margin: 10px 0;"></p>
                         <button class="btn btn-primary" onclick="logOcrEntry()">Log Entry to DB</button>
                     </div>
                </div>
            </div>
        </div>

        <!-- REGISTRY -->
        <div id="page-registry" class="page">
            <h2 style="margin-bottom: 20px;">Cloud Fleet DB</h2>
            <div class="search-bar">
                <input type="text" id="reg-search" class="search-input" placeholder="Search..." onkeyup="renderUI()">
                <button class="btn btn-primary" onclick="document.getElementById('add-modal').style.display='flex'">+ Add Bus</button>
            </div>
            <div class="card table-container">
                <table>
                    <thead><tr><th>#</th><th>Bus No.</th><th>Route</th><th>Driver</th><th>Capacity</th><th>Status</th><th>Action</th></tr></thead>
                    <tbody id="reg-tbody"></tbody>
                </table>
            </div>
        </div>

        <!-- LOG -->
        <div id="page-log" class="page">
            <h2 style="margin-bottom: 20px;">Database Logs</h2>
            <div class="search-bar">
                <input type="text" id="log-search" class="search-input" placeholder="Search..." onkeyup="renderUI()">
                <div style="display:flex; gap:10px;">
                    <button class="btn btn-outline" style="color:var(--warn)" onclick="clearLogs()">Clear DB Logs</button>
                </div>
            </div>
            <div class="card table-container">
                <table>
                    <thead><tr><th>#</th><th>Bus No.</th><th>Route</th><th>Time</th><th>Method</th><th>Status</th></tr></thead>
                    <tbody id="log-tbody"></tbody>
                </table>
            </div>
        </div>
    </main>

    <div class="toast-stack" id="toast-stack"></div>

    <div class="modal-overlay" id="add-modal">
        <div class="modal">
            <h2 style="margin-bottom: 20px;">Add New Bus</h2>
            <div class="form-group"><label>Bus Number</label><input type="text" id="add-busNo"></div>
            <div class="form-group"><label>Route Name</label><input type="text" id="add-route"></div>
            <div class="form-group"><label>Driver</label><input type="text" id="add-driver"></div>
            <div class="form-group"><label>Capacity</label><input type="number" id="add-cap" value="40"></div>
            <div style="margin-top:20px; display:flex; justify-content:flex-end; gap:10px;">
                <button class="btn btn-outline" onclick="document.getElementById('add-modal').style.display='none'">Cancel</button>
                <button class="btn btn-primary" onclick="saveBus()">Save</button>
            </div>
        </div>
    </div>

    <script>
        let registry = [];
        let logs = [];
        let startTime = Date.now();
        let autoSimInterval = null;
        let lastOcrResult = null;

        async function fetchData() {
            try {
                let res = await fetch('/api/data');
                let data = await res.json();
                registry = data.registry;
                logs = data.logs;
                document.getElementById('global-loader').style.opacity = '0';
                setTimeout(()=> document.getElementById('global-loader').style.display = 'none', 500);
                renderUI();
            } catch (e) {
                showToast("DB Connection Error!", "orange");
            }
        }

        async function pushEntry(busNo, route, method, status) {
            let timeStr = new Date().toLocaleTimeString();
            await fetch('/api/entry', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({busNo, route, time: timeStr, method, status})
            });
            await fetchData();
            document.getElementById("oled-content").innerHTML = `> DB WRITE SUCCESS...<br>> PLATE : ${busNo}<br>> TIME  : ${timeStr}<br>> STATUS: ${status}`;
        }

        function renderUI() {
            // Stats
            document.getElementById("stat-entries").textContent = logs.length;
            document.getElementById("stat-arrived").textContent = registry.filter(b => b.status === "Arrived").length;
            document.getElementById("stat-unknown").textContent = logs.filter(l => l.status === "UNKNOWN").length;
            
            // Render Feed
            let feed = document.getElementById("feed-list");
            feed.innerHTML = "";
            let fb = logs.slice(0, 15);
            if(fb.length === 0) feed.innerHTML = "<div class='empty-state'>Awaiting entries...</div>";
            fb.forEach(l => {
                let isMatch = l.status === "MATCHED";
                feed.innerHTML += `
                    <div class="feed-item">
                        <div class="feed-badge" style="background:${isMatch? 'var(--accent2)' : 'var(--warn)'}">${l.busNo.substring(0,2)}</div>
                        <div style="flex:1"><div style="font-weight:600">${l.busNo} ${l.route?'— '+l.route:''}</div><div style="font-size:0.85rem;color:var(--muted)">${l.time}</div></div>
                        <div style="font-weight:700; color:${isMatch?'var(--accent)':'var(--warn)'}">${l.status}</div>
                    </div>`;
            });

            // Registry Table
            let rq = document.getElementById('reg-search').value.toLowerCase();
            let rHtml = "";
            registry.filter(b => b.busNo.toLowerCase().includes(rq)).forEach((b,i) => {
                let bg = b.status === "Arrived" ? "badge-green" : "badge-grey";
                rHtml += `<tr><td>${i+1}</td><td class="mono-text">${b.busNo}</td><td>${b.route}</td><td>${b.driver}</td><td>${b.cap}</td><td><span class="badge ${bg}">${b.status}</span></td><td><button class="btn btn-outline" style="color:var(--warn); padding:4px;" onclick="removeBus('${b.busNo}')">Del</button></td></tr>`;
            });
            document.getElementById('reg-tbody').innerHTML = rHtml;

            // Log Table
            let lq = document.getElementById('log-search').value.toLowerCase();
            let lHtml = "";
            logs.filter(l => l.busNo.toLowerCase().includes(lq)).forEach((l,i) => {
                let mb = l.method === "AUTO" ? "badge-blue" : "badge-grey";
                let sb = l.status === "MATCHED" ? "badge-green" : "badge-red";
                lHtml += `<tr><td>${logs.length-i}</td><td class="mono-text">${l.busNo}</td><td>${l.route||'-'}</td><td>${l.time}</td><td><span class="badge ${mb}">${l.method}</span></td><td><span class="badge ${sb}">${l.status}</span></td></tr>`;
            });
            document.getElementById('log-tbody').innerHTML = lHtml;

            // Chart Update (naive based on mock hours)
            let slots = [0,0,0,0,0,0,0,0];
            logs.forEach(l => {
                let ts = new Date(l.timestamp);
                let hi = Math.floor((ts.getHours()-6)/2);
                if(hi>=0 && hi<=7) slots[hi]++;
            });
            let max = Math.max(...slots, 5);
            let cHtml = ""; let labels=["6-8","8-10","10-12","12-14","14-16","16-18","18-20","20-22"];
            for(let i=0; i<8; i++) cHtml += `<div class="bar" style="height:${(slots[i]/max)*100}%"><span>${labels[i]}</span></div>`;
            document.getElementById('bar-chart').innerHTML = cHtml;
        }

        async function simulateEntry() {
            let isMatched = Math.random() > 0.15;
            let status = isMatched ? "MATCHED" : "UNKNOWN";
            let bus = isMatched && registry.length > 0 ? registry[Math.floor(Math.random()*registry.length)] : { busNo: "TNXX" + Math.floor(1000+Math.random()*8999), route: "" };
            await pushEntry(bus.busNo, bus.route, "AUTO", status);
            showToast(`Detected vehicle: ${bus.busNo}`, isMatched ? "green" : "orange");
        }

        async function saveBus() {
            let busNo = document.getElementById("add-busNo").value.toUpperCase();
            if(!busNo) return;
            await fetch('/api/bus', { method: 'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({
                busNo, route: document.getElementById("add-route").value, driver: document.getElementById("add-driver").value, cap: document.getElementById("add-cap").value
            })});
            document.getElementById('add-modal').style.display='none';
            await fetchData();
            showToast("Saved to DB", "green");
        }

        async function removeBus(busNo) {
            if(confirm(`Delete ${busNo} from DB?`)) {
                await fetch(`/api/bus/${busNo}`, { method: 'DELETE' });
                await fetchData();
                showToast("Deleted from DB", "orange");
            }
        }

        async function clearLogs() {
            if(confirm("Clear all logs in DB?")) {
                await fetch('/api/logs', { method: 'DELETE' });
                await fetchData();
                showToast("Logs dropped", "orange");
            }
        }

        function runOcr() {
            document.getElementById('cam-panel').classList.add('processing');
            document.getElementById('cam-scanline').style.display = 'block';
            let steps = [document.getElementById('s1'),document.getElementById('s2'),document.getElementById('s3')];
            steps.forEach(s => s.textContent = s.textContent.replace('✅','⬜'));
            document.getElementById('ocr-result').style.display = 'none';
            setTimeout(()=> steps[0].textContent = steps[0].textContent.replace('⬜','✅'), 800);
            setTimeout(()=> steps[1].textContent = steps[1].textContent.replace('⬜','✅'), 1600);
            setTimeout(()=> {
                steps[2].textContent = steps[2].textContent.replace('⬜','✅');
                document.getElementById('cam-panel').classList.remove('processing');
                document.getElementById('cam-scanline').style.display='none';
                let isMatch = Math.random() > 0.3;
                let b = isMatch ? registry[Math.floor(Math.random()*registry.length)] : {busNo:'TNZZ8901',route:''};
                lastOcrResult = {busNo:b.busNo, route:b.route, status:isMatch?"MATCHED":"UNKNOWN"};
                document.getElementById('ocr-res-plate').textContent = b.busNo;
                document.getElementById('ocr-res-status').textContent = isMatch ? "✓ FOUND" : "✗ NOT FOUND";
                document.getElementById('ocr-res-status').style.color = isMatch ? 'var(--accent)' : 'var(--warn)';
                document.getElementById('ocr-result').style.display = 'block';
            }, 2400);
        }

        async function logOcrEntry() {
            if(!lastOcrResult) return;
            await pushEntry(lastOcrResult.busNo, lastOcrResult.route, "OCR", lastOcrResult.status);
            document.getElementById('ocr-result').style.display = 'none';
            showToast("OCR Entry logged to DB", "green");
        }

        function toggleAutoSim() {
            let btn = document.getElementById("auto-sim-btn");
            if(autoSimInterval) { clearInterval(autoSimInterval); autoSimInterval = null; btn.textContent="Auto-Simulate: OFF"; btn.classList.remove("btn-primary"); btn.classList.add("btn-outline"); }
            else { autoSimInterval = setInterval(simulateEntry, 30000); btn.textContent="Auto-Simulate: ON"; btn.classList.add("btn-primary"); btn.classList.remove("btn-outline"); }
        }

        function switchPage(pageId) {
            document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            document.getElementById(`page-${pageId}`).classList.add('active');
            event.currentTarget.classList.add('active');
        }
        function toggleTheme() { document.body.classList.toggle('light-mode'); }
        function showToast(msg, clr) {
            let stk = document.getElementById("toast-stack");
            let t = document.createElement("div"); t.className = "toast";
            t.style.borderLeft = `4px solid ${clr==='green'?'var(--accent)':'var(--warn)'}`;
            t.textContent = msg; stk.appendChild(t);
            if(stk.children.length>4) stk.removeChild(stk.firstElementChild);
            setTimeout(()=> { t.style.animation="slideOut 0.4s ease forwards"; setTimeout(()=>t.remove(),400); }, 3000);
        }

        setInterval(() => {
            let d = Math.floor((Date.now() - startTime)/1000);
            document.getElementById("stat-uptime").textContent = `${String(Math.floor(d/3600)).padStart(2,'0')}:${String(Math.floor((d%3600)/60)).padStart(2,'0')}:${String(d%60).padStart(2,'0')}`;
        }, 1000);

        fetchData(); // Kickoff
    </script>
</body>
</html>
''')
