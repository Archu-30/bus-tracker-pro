"""
# pip install pywebview
# python busvision_app.py
"""

import webview

HTML_CONTENT = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>BusVision</title>
    <link href="https://fonts.googleapis.com/css2?family=Space+Mono:ital,wght@0,400;0,700;1,400&family=Syne:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg: #0a0c10;
            --surface: #111318;
            --surface2: #181b22;
            --border: #1f2330;
            --accent: #00e5a0;
            --accent-glow: rgba(0, 229, 160, 0.2);
            --accent2: #0062ff;
            --warn: #ff6b35;
            --text: #e8eaf0;
            --muted: #5a6070;
            --grid: rgba(0, 229, 160, 0.05);
            --glass: rgba(10, 12, 16, 0.85);
            --oled-bg: #031008;
            --oled-text: #00ff66;
            --shadow-sm: 0 4px 12px rgba(0,0,0,0.4);
        }

        body.light-mode {
            --bg: #f5f7fa;
            --surface: #ffffff;
            --surface2: #e9ecef;
            --border: #dee2e6;
            --accent: #00b377;
            --accent-glow: rgba(0, 179, 119, 0.2);
            --accent2: #0056e0;
            --warn: #e8551f;
            --text: #1a1d24;
            --muted: #6c757d;
            --grid: rgba(0, 0, 0, 0.05);
            --glass: rgba(255, 255, 255, 0.85);
            --oled-bg: #e6f7ec;
            --oled-text: #00b377;
            --shadow-sm: 0 4px 12px rgba(0,0,0,0.1);
        }

        * { box-sizing: border-box; margin: 0; padding: 0; }

        body {
            font-family: 'Syne', sans-serif;
            background-color: var(--bg);
            color: var(--text);
            min-height: 100vh;
            overflow-x: hidden;
            transition: background-color 0.3s, color 0.3s;
        }

        body::before {
            content: '';
            position: fixed;
            top: 0; left: 0; right: 0; bottom: 0;
            background: linear-gradient(var(--grid) 1px, transparent 1px), 
                        linear-gradient(90deg, var(--grid) 1px, transparent 1px);
            background-size: 30px 30px;
            z-index: -1;
            pointer-events: none;
        }

        /* Typography & Resets */
        h1, h2, h3 { font-weight: 700; margin-bottom: 20px; }
        .mono-text { font-family: 'Space Mono', monospace; }
        ::-webkit-scrollbar { width: 8px; height: 8px; }
        ::-webkit-scrollbar-track { background: var(--surface); border-radius: 4px; }
        ::-webkit-scrollbar-thumb { background: var(--border); border-radius: 4px; }
        ::-webkit-scrollbar-thumb:hover { background: var(--muted); }

        /* Navbar */
        .navbar {
            position: sticky;
            top: 0;
            z-index: 100;
            backdrop-filter: blur(10px);
            background: var(--glass);
            padding: 15px 30px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid var(--border);
        }
        .logo { font-weight: 800; font-size: 1.4rem; letter-spacing: 2px; }
        .tabs { display: flex; gap: 10px; }
        .tab-btn {
            background: transparent; border: none; color: var(--muted);
            font-weight: 600; font-size: 1rem; padding: 10px 15px;
            cursor: pointer; border-bottom: 2px solid transparent;
            transition: all 0.2s; font-family: inherit;
        }
        .tab-btn.active, .tab-btn:hover { color: var(--text); }
        .tab-btn.active { border-bottom: 2px solid var(--accent); }
        .nav-right { display: flex; align-items: center; gap: 20px; }
        .status-badge {
            background: rgba(0, 229, 160, 0.1); color: var(--accent);
            padding: 5px 12px; border-radius: 20px; font-size: 0.85rem;
            font-weight: 700; display: flex; align-items: center; gap: 8px;
            border: 1px solid var(--accent-glow);
        }
        .pulse { width: 8px; height: 8px; background: var(--accent); border-radius: 50%; animation: pulseAnim 1.5s infinite; }
        @keyframes pulseAnim { 0% { box-shadow: 0 0 0 0 var(--accent-glow); } 70% { box-shadow: 0 0 0 6px transparent; } 100% { box-shadow: 0 0 0 0 transparent; } }
        .theme-btn { background: var(--surface2); border: 1px solid var(--border); color: var(--text); padding: 8px 12px; border-radius: 6px; cursor: pointer; transition: 0.2s; }
        .theme-btn:hover { background: var(--border); }

        /* Pages */
        .page { display: none; animation: pageIn 0.4s ease-out forwards; padding: 30px; }
        .page.active { display: block; }
        @keyframes pageIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }

        /* General Layout */
        .card { background: var(--surface2); border: 1px solid var(--border); border-radius: 8px; padding: 20px; transition: 0.3s; }
        .btn { padding: 10px 20px; border-radius: 4px; font-weight: 600; font-family: inherit; cursor: pointer; font-size: 0.95rem; transition: all 0.2s; display: inline-flex; align-items: center; justify-content: center; border: none; }
        .btn-primary { background: var(--accent); color: #0a0c10; }
        .btn-primary:hover { filter: brightness(1.1); transform: translateY(-1px); }
        .btn-outline { background: transparent; border: 1px solid var(--border); color: var(--text); }
        .btn-outline:hover { background: var(--surface); }

        /* Dashboard specific */
        .stats-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1.5rem; margin-bottom: 20px; }
        .stat-card { background: var(--surface); border: 1px solid var(--border); border-top: 4px solid; border-radius: 8px; padding: 20px; position: relative; overflow: hidden; }
        .stat-title { color: var(--muted); font-size: 0.95rem; font-weight: 600; margin-bottom: 10px; }
        .stat-value { font-size: 2.5rem; font-weight: 700; }
        .sparkline { position: absolute; bottom: 0; right: 0; width: 50%; height: 40px; opacity: 0.5; }

        .dash-grid { display: grid; grid-template-columns: 1.2fr 1fr; gap: 1.5rem; margin-bottom: 20px; }
        .feed-card { height: 430px; overflow-y: auto; padding: 0; display:flex; flex-direction: column;}
        .feed-card h2 { padding: 20px; margin: 0; border-bottom: 1px solid var(--border); position: sticky; top: 0; background: var(--surface2); z-index: 2; }
        .feed-list { padding: 20px; }
        .feed-item { display: flex; align-items: center; padding: 12px; border-bottom: 1px dashed var(--border); gap: 15px; animation: slideIn 0.4s ease-out; }
        @keyframes slideIn { from { opacity: 0; transform: translateX(-20px); } to { opacity: 1; transform: translateX(0); } }
        .feed-badge { color: #fff; width: 44px; height: 44px; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-weight: 700; font-family: 'Space Mono', monospace; font-size: 0.9rem;}
        .feed-info { flex: 1; }
        .feed-route { font-weight: 600; margin-bottom: 4px; font-size: 0.95rem;}
        .feed-time { font-size: 0.85rem; color: var(--muted); font-family: 'Space Mono', monospace;}
        .feed-status { font-weight: 700; font-size: 0.85rem; }
        .empty-state { color: var(--muted); font-style: italic; text-align: center; padding: 20px; }

        .dash-right { display: flex; flex-direction: column; gap: 1.5rem; height: 430px; }
        .oled-panel { flex: 1; background: var(--oled-bg); border: 2px solid var(--border); display: flex; align-items: center; padding: 20px; box-shadow: inset 0 0 20px rgba(0,0,0,0.5); }
        .oled-content { font-family: 'Space Mono', monospace; color: var(--oled-text); font-size: 1.1rem; text-shadow: 0 0 5px var(--oled-text); line-height: 1.5; white-space: pre-wrap; }
        .chart-card { flex: 1.5; display: flex; flex-direction: column; }
        .bar-chart { flex: 1; display: flex; align-items: flex-end; gap: 10px; margin-top: 10px; border-bottom: 1px solid var(--border); padding-bottom: 5px; }
        .bar { flex: 1; background: var(--accent2); min-height: 2px; transition: height 0.5s ease; border-radius: 4px 4px 0 0; position: relative; opacity: 0.8; }
        .bar:hover { opacity: 1; }
        .bar span { position: absolute; bottom: -20px; left: 50%; transform: translateX(-50%); font-size: 0.75rem; color: var(--muted); font-family: 'Space Mono', monospace; }

        .actions-row { display: flex; gap: 15px; }
        .actions-row .btn { padding: 15px; font-size: 1.1rem; }

        /* OCR Engine specific */
        .ocr-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
        .cam-panel { background: #000; height: 350px; position: relative; border: 1px solid var(--border); transition: opacity 0.5s ease; display:flex; flex-direction: column; justify-content: flex-end; align-items: center; padding: 20px; border-radius: 8px; overflow: hidden; }
        .cam-panel.processing { opacity: 0.5; }
        .corner { position: absolute; width: 30px; height: 30px; border-style: solid; border-color: var(--accent); }
        .corner.t-l { top: 20px; left: 20px; border-width: 2px 0 0 2px; }
        .corner.t-r { top: 20px; right: 20px; border-width: 2px 2px 0 0; }
        .corner.b-l { bottom: 20px; left: 20px; border-width: 0 0 2px 2px; }
        .corner.b-r { bottom: 20px; right: 20px; border-width: 0 2px 2px 0; }
        .cam-scanline { position: absolute; left: 0; width: 100%; height: 4px; background: var(--accent); box-shadow: 0 0 15px var(--accent); animation: scan 1.5s linear infinite; z-index: 10; display: none;}
        @keyframes scan { 0% { top: 0%; opacity: 0; } 10% { opacity: 1; } 90% { opacity: 1; } 100% { top: 100%; opacity: 0; } }
        .cam-status { position: absolute; top: 20px; left: 20px; font-weight: 700; color: var(--warn); display: flex; align-items: center; gap: 8px; font-family: 'Space Mono', monospace; z-index: 2;}
        .ocr-pipeline { display: flex; flex-direction: column; gap: 12px; }
        .ocr-step { display: flex; align-items: center; gap: 15px; padding: 15px; background: var(--surface); border: 1px solid var(--border); border-radius: 6px; font-size: 1.05rem; font-weight: 600;}
        .ocr-result-box { margin-top: 15px; padding: 20px; background: var(--surface); border: 1px dashed var(--accent); border-radius: 6px; text-align: center; display: none; animation: pageIn 0.3s forwards;}

        /* Registry & Log specific */
        .search-bar { display: flex; justify-content: space-between; margin-bottom: 15px; }
        .search-input { background: var(--surface2); border: 1px solid var(--border); color: var(--text); padding: 10px 15px; border-radius: 4px; width: 320px; font-family: inherit; font-size: 0.95rem; }
        .search-input:focus { outline: none; border-color: var(--accent); }
        .table-container { overflow-x: auto; background: var(--surface); border: 1px solid var(--border); border-radius: 8px; }
        table { width: 100%; border-collapse: collapse; text-align: left; }
        th, td { padding: 15px; border-bottom: 1px solid var(--border); font-size: 0.95rem;}
        th { background: var(--surface2); color: var(--muted); font-weight: 600; text-transform: uppercase; font-size: 0.85rem;}
        tr:last-child td { border-bottom: none; }
        .badge { padding: 5px 10px; border-radius: 20px; font-size: 0.75rem; font-weight: 700; font-family: 'Space Mono', monospace; letter-spacing: 0.5px;}
        .badge-green { background: rgba(0, 229, 160, 0.1); color: var(--accent); }
        .badge-grey { background: rgba(90, 96, 112, 0.1); color: var(--muted); }
        .badge-red { background: rgba(255, 107, 53, 0.1); color: var(--warn); }
        .badge-blue { background: rgba(0, 98, 255, 0.1); color: var(--accent2); }

        /* Modal */
        .modal-overlay { position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.7); backdrop-filter: blur(4px); z-index: 2000; display: none; align-items: center; justify-content: center; }
        .modal { width: 420px; background: var(--surface); padding: 25px; border-radius: 8px; border: 1px solid var(--border); box-shadow: var(--shadow-sm); animation: pageIn 0.3s forwards;}
        .form-group { display: flex; flex-direction: column; gap: 8px; margin-bottom: 15px; }
        .form-group label { color: var(--muted); font-size: 0.9rem; font-weight: 600;}
        .form-group input { background: var(--surface2); border: 1px solid var(--border); color: var(--text); padding: 12px; border-radius: 4px; font-family: inherit; font-size: 1rem; transition: 0.2s;}
        .form-group input:focus { outline: none; border-color: var(--accent); }

        /* Toasts */
        .toast-stack { position: fixed; bottom: 20px; right: 20px; display: flex; flex-direction: column; gap: 10px; z-index: 1000; pointer-events: none;}
        .toast { background: var(--surface2); color: var(--text); padding: 15px 20px; border-radius: 6px; box-shadow: var(--shadow-sm); animation: slideInRight 0.3s ease; min-width: 250px; font-weight: 500; border: 1px solid var(--border);}
        @keyframes slideInRight { from { opacity: 0; transform: translateX(100%); } to { opacity: 1; transform: translateX(0); } }
        @keyframes slideOut { from { opacity: 1; transform: translateX(0); } to { opacity: 0; transform: translateX(120%); } }
    </style>
</head>
<body>
    <nav class="navbar">
        <div class="logo">BUS<span style="color:var(--accent)">●</span>VISION</div>
        <div class="tabs">
            <button class="tab-btn active" onclick="switchPage('dashboard')">Dashboard</button>
            <button class="tab-btn" onclick="switchPage('ocr')">OCR Engine</button>
            <button class="tab-btn" onclick="switchPage('registry')">Bus Registry</button>
            <button class="tab-btn" onclick="switchPage('log')">Entry Log</button>
        </div>
        <div class="nav-right">
            <div class="status-badge"><span class="pulse"></span> LIVE</div>
            <button class="theme-btn" onclick="toggleTheme()">🌓</button>
        </div>
    </nav>

    <main>
        <!-- PAGE 1: DASHBOARD -->
        <div id="page-dashboard" class="page active">
            <div class="stats-row">
                <div class="stat-card" style="border-top-color: var(--accent)">
                    <div class="stat-title">Total Entries Today</div>
                    <div class="stat-value" id="stat-entries">0</div>
                    <svg class="sparkline" viewBox="0 0 100 30" preserveAspectRatio="none"><path d="M 0 30" id="spark-entries" fill="none" stroke="var(--accent)" stroke-width="2"/></svg>
                </div>
                <div class="stat-card" style="border-top-color: var(--accent2)">
                    <div class="stat-title">Buses Arrived</div>
                    <div class="stat-value" id="stat-arrived">0</div>
                    <svg class="sparkline" viewBox="0 0 100 30" preserveAspectRatio="none"><path d="M 0 30" id="spark-arrived" fill="none" stroke="var(--accent2)" stroke-width="2"/></svg>
                </div>
                <div class="stat-card" style="border-top-color: var(--warn)">
                    <div class="stat-title">Unknown Vehicles</div>
                    <div class="stat-value" id="stat-unknown">0</div>
                    <svg class="sparkline" viewBox="0 0 100 30" preserveAspectRatio="none"><path d="M 0 30" id="spark-unknown" fill="none" stroke="var(--warn)" stroke-width="2"/></svg>
                </div>
                <div class="stat-card" style="border-top-color: var(--muted)">
                    <div class="stat-title">System Uptime</div>
                    <div class="stat-value mono-text" id="stat-uptime">00:00:00</div>
                </div>
            </div>

            <div class="dash-grid">
                <div class="card feed-card">
                    <h2>Live Entry Feed</h2>
                    <div class="feed-list" id="feed-list">
                        <div class="empty-state">Awaiting vehicle detection...</div>
                    </div>
                </div>
                <div class="dash-right">
                    <div class="card oled-panel">
                        <div class="oled-content" id="oled-content">
                            -- SYSTEM INTIALIZING --<br>
                            Awaiting camera feed data...
                        </div>
                    </div>
                    <div class="card chart-card">
                        <h2>Hourly Traffic</h2>
                        <div class="bar-chart" id="bar-chart">
                            <!-- JS populated -->
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="actions-row">
                <button class="btn btn-primary" style="flex: 2" onclick="simulateEntry()">● SIMULATE ENTRY</button>
                <button class="btn btn-outline" style="flex: 1" id="auto-sim-btn" onclick="toggleAutoSim()">Auto-Simulate: OFF</button>
            </div>
        </div>

        <!-- PAGE 2: OCR ENGINE -->
        <div id="page-ocr" class="page">
            <h2 style="margin-bottom: 20px;">ANPR / OCR Pipeline Module</h2>
            <div class="ocr-grid">
                <div class="card cam-panel" id="cam-panel">
                    <div class="corner t-l"></div><div class="corner t-r"></div>
                    <div class="corner b-l"></div><div class="corner b-r"></div>
                    <div class="cam-scanline" id="cam-scanline"></div>
                    
                    <div class="cam-status">
                        <span class="pulse" style="background:var(--warn); animation-duration:1s"></span>
                        SCANNING GATE
                    </div>

                    <div style="text-align:center; z-index: 3;">
                        <div class="badge badge-grey" style="margin-bottom: 20px; font-size: 0.8rem; border: 1px solid var(--border);">
                            ⚠ Simulated OCR — No real ANPR hardware
                        </div><br>
                        <input type="file" id="ocr-upload" accept="image/*" style="display:none" onchange="startOcrSimulation()">
                        <label for="ocr-upload" class="btn btn-outline" style="background: var(--surface); color: var(--text);">Upload Image</label>
                    </div>
                </div>

                <div>
                    <div class="card ocr-pipeline">
                        <h3 style="margin-bottom: 5px;">Processing Steps</h3>
                        <div class="ocr-step"><span class="ocr-step-icon">⬜</span> Step 1: Frame Capture</div>
                        <div class="ocr-step"><span class="ocr-step-icon">⬜</span> Step 2: Pre-processing</div>
                        <div class="ocr-step"><span class="ocr-step-icon">⬜</span> Step 3: OCR Engine</div>
                        <div class="ocr-step"><span class="ocr-step-icon">⬜</span> Step 4: Registry Match</div>
                        <div class="ocr-step"><span class="ocr-step-icon">⬜</span> Step 5: Cloud Sync</div>
                    </div>
                    
                    <div class="ocr-result-box" id="ocr-result">
                        <div class="mono-text" id="ocr-res-plate" style="font-size:2.5rem; font-weight:700;"></div>
                        <div style="color:var(--muted); font-family: 'Space Mono', monospace; margin-top:5px;" id="ocr-res-conf"></div>
                        <div style="margin-top:15px; font-weight:700; font-size: 1.1rem; padding: 10px; border-radius:4px; background:var(--surface2);" id="ocr-res-status"></div>
                        <button class="btn btn-primary" style="margin-top:20px; width:100%;" onclick="logOcrEntry()">Log This Entry</button>
                    </div>
                </div>
            </div>
        </div>

        <!-- PAGE 3: BUS REGISTRY -->
        <div id="page-registry" class="page">
            <h2 style="margin-bottom: 20px;">System Bus Registry</h2>
            <div class="search-bar">
                <input type="text" id="reg-search" class="search-input" placeholder="Search by bus number or route..." onkeyup="renderRegistry()">
                <button class="btn btn-primary" onclick="openModal()">+ Add Bus</button>
            </div>
            <div class="card">
                <div style="margin-bottom:15px; color:var(--muted); font-weight: 600; font-size: 0.95rem;" id="reg-count">Total: 0</div>
                <div class="table-container">
                    <table>
                        <thead>
                            <tr><th>#</th><th>Bus No.</th><th>Route</th><th>Driver</th><th>Capacity</th><th>Status</th><th>Action</th></tr>
                        </thead>
                        <tbody id="reg-tbody"></tbody>
                    </table>
                </div>
            </div>
        </div>

        <!-- PAGE 4: ENTRY LOG -->
        <div id="page-log" class="page">
            <h2 style="margin-bottom: 20px;">Daily Entry Diagnostics Log</h2>
            <div class="search-bar">
                <input type="text" id="log-search" class="search-input" placeholder="Filter by bus number..." onkeyup="renderLogs()">
                <div style="display:flex; gap:10px;">
                    <button class="btn btn-outline" onclick="exportCSV()">Export CSV</button>
                    <button class="btn btn-outline" style="color:var(--warn); border-color:var(--warn)" onclick="clearLogs()">Clear Log</button>
                </div>
            </div>
            <div class="card">
                <div class="table-container">
                    <table>
                        <thead>
                            <tr><th>#</th><th>Bus No.</th><th>Route</th><th>Time</th><th>Method</th><th>Status</th></tr>
                        </thead>
                        <tbody id="log-tbody"></tbody>
                    </table>
                </div>
            </div>
        </div>
    </main>

    <div class="toast-stack" id="toast-stack"></div>

    <!-- Add Bus Modal -->
    <div class="modal-overlay" id="add-modal">
        <div class="modal">
            <h2 style="margin-bottom: 20px;">Add New Bus</h2>
            <div class="form-group">
                <label>Bus Number</label>
                <input type="text" id="add-busNo" placeholder="e.g. TN01AB1234">
            </div>
            <div class="form-group">
                <label>Route Name</label>
                <input type="text" id="add-route" placeholder="e.g. Campus A to Block 4">
            </div>
            <div class="form-group">
                <label>Driver Name</label>
                <input type="text" id="add-driver">
            </div>
            <div class="form-group">
                <label>Capacity</label>
                <input type="number" id="add-cap" value="40">
            </div>
            <div style="margin-top:25px; display:flex; gap:10px; justify-content:flex-end;">
                <button class="btn btn-outline" onclick="closeModal()">Cancel</button>
                <button class="btn btn-primary" onclick="saveNewBus()">Save Bus</button>
            </div>
        </div>
    </div>

    <script>
        // Data Configuration
        let registry = [
            { busNo: "TN01AB1234", route: "Chennai Central to Tambaram", driver: "Murugan", cap: 40, status: "Pending" },
            { busNo: "TN44CD5678", route: "Koyambedu to Guindy", driver: "Karthik", cap: 45, status: "Pending" },
            { busNo: "TN22EF9012", route: "Anna Nagar to Velachery", driver: "Ramesh", cap: 50, status: "Pending" },
            { busNo: "TN33GH3456", route: "Perambur to Chromepet", driver: "Suresh", cap: 40, status: "Pending" },
            { busNo: "TN55IJ7890", route: "Adyar to Sholinganallur", driver: "Prakash", cap: 60, status: "Pending" },
            { busNo: "TN66KL2345", route: "Porur to OMR IT Corridor", driver: "Vikram", cap: 45, status: "Pending" },
            { busNo: "TN77MN6789", route: "Avadi to Poonamallee", driver: "Dinesh", cap: 55, status: "Pending" },
            { busNo: "TN88OP1234", route: "Ambattur to Madhavaram", driver: "Mani", cap: 40, status: "Pending" },
            { busNo: "TN99QR5678", route: "Thiruvanmiyur to Perungudi", driver: "Senthil", cap: 35, status: "Pending" },
            { busNo: "TN11ST9012", route: "Manali to Ennore Port", driver: "Gokul", cap: 50, status: "Pending" }
        ];
        let logs = [];
        let chartSlots = [0,0,0,0,0,0,0,0]; // 6-8, 8-10, 10-12, 12-14, 14-16, 16-18, 18-20, 20-22
        
        let historyEntries = [0,0,0,0,0,0];
        let historyArrived = [0,0,0,0,0,0];
        let historyUnknown = [0,0,0,0,0,0];

        let autoSimInterval = null;
        let lastOcrResult = null;
        let startTime = Date.now();

        // Boot Sequence
        document.addEventListener("DOMContentLoaded", () => {
            setTimeout(() => {
                showToast("System Online — ESP32-CAM initialized · Firebase connected", "green");
                prePopulate();
                updateStats();
                startUptime();
                renderRegistry();
                renderLogs();
                renderChart();
            }, 500);
        });

        // Core Functions
        function switchPage(pageId) {
            document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            document.getElementById(`page-${pageId}`).classList.add('active');
            event.currentTarget.classList.add('active');
        }

        function toggleTheme() {
            document.body.classList.toggle('light-mode');
            let btn = document.querySelector('.theme-btn');
            btn.textContent = document.body.classList.contains('light-mode') ? "🌞" : "🌓";
        }

        function showToast(msg, colorType) {
            let stack = document.getElementById("toast-stack");
            let toast = document.createElement("div");
            toast.className = "toast";
            let color = colorType === "green" ? "var(--accent)" : "var(--warn)";
            toast.style.borderLeft = `4px solid ${color}`;
            toast.innerHTML = msg;
            stack.appendChild(toast);
            
            if(stack.children.length > 4) stack.removeChild(stack.firstElementChild);
            
            setTimeout(() => {
                toast.style.animation = "slideOut 0.4s ease forwards";
                setTimeout(() => toast.remove(), 400);
            }, 4000);
        }

        function startUptime() {
            setInterval(() => {
                let d = Math.floor((Date.now() - startTime) / 1000);
                let h = String(Math.floor(d / 3600)).padStart(2, '0');
                let m = String(Math.floor((d % 3600) / 60)).padStart(2, '0');
                let s = String(d % 60).padStart(2, '0');
                document.getElementById("stat-uptime").textContent = `${h}:${m}:${s}`;
            }, 1000);
        }

        function updateSparkline(id, dataArray) {
            if(dataArray.length < 2) return;
            let max = Math.max(...dataArray, 5);
            let path = `M 0 ${30 - (dataArray[0]/max)*28}`;
            let step = 100 / (dataArray.length - 1);
            for(let i=1; i<dataArray.length; i++) {
                path += ` L ${i * step} ${30 - (dataArray[i]/max)*28}`;
            }
            let el = document.getElementById(id);
            if(el) el.setAttribute("d", path);
        }

        function updateStats() {
            let tEntries = logs.length;
            let tArrived = registry.filter(b => b.status === "Arrived").length;
            let tUnknown = logs.filter(l => l.status === "UNKNOWN").length;
            
            document.getElementById("stat-entries").textContent = tEntries;
            document.getElementById("stat-arrived").textContent = tArrived;
            document.getElementById("stat-unknown").textContent = tUnknown;
            
            historyEntries.shift(); historyEntries.push(tEntries);
            historyArrived.shift(); historyArrived.push(tArrived);
            historyUnknown.shift(); historyUnknown.push(tUnknown);
            
            updateSparkline("spark-entries", historyEntries);
            updateSparkline("spark-arrived", historyArrived);
            updateSparkline("spark-unknown", historyUnknown);
        }

        function prePopulate() {
            let now = new Date();
            for(let i=0; i<3; i++) {
                let bus = registry[Math.floor(Math.random()*registry.length)];
                let pt = new Date(now.getTime() - (Math.random() * 30 + 15) * 60000);
                addEntry(bus.busNo, bus.route, "AUTO", "MATCHED", pt, false);
            }
            if(logs.length > 0) {
                let l = logs[0];
                document.getElementById("oled-content").innerHTML = 
                    `> INITIALIZED...<br>> LAST: ${l.busNo}<br>> TIME: ${l.time}<br>> STAT: ${l.status}`;
            }
        }

        function addEntry(busNo, route, method, status, timeObj, showOledToggle = true) {
            if(status === "MATCHED") {
                let idx = registry.findIndex(b => b.busNo === busNo);
                if(idx !== -1) registry[idx].status = "Arrived";
            }
            
            let timeStr = timeObj.toLocaleTimeString();
            logs.unshift({ busNo, route, time: timeStr, timeObj, method, status });
            
            // Update Feed UI
            let feed = document.getElementById("feed-list");
            let empty = feed.querySelector(".empty-state");
            if(empty) empty.remove();
            
            let el = document.createElement("div");
            el.className = "feed-item";
            let isMatch = status === "MATCHED";
            el.innerHTML = `
                <div class="feed-badge" style="background:${isMatch? 'var(--accent2)' : 'var(--warn)'}">${busNo.substring(0,2)}</div>
                <div class="feed-info">
                    <div class="feed-route">${busNo} ${route ? '— ' + route : ''}</div>
                    <div class="feed-time">${timeStr}</div>
                </div>
                <div class="feed-status" style="color:${isMatch? 'var(--accent)' : 'var(--warn)'}">${status}</div>
            `;
            feed.prepend(el);
            if(feed.children.length > 15) feed.lastElementChild.remove();
            
            // Update OLED
            if(showOledToggle) {
                document.getElementById("oled-content").innerHTML = 
                    `> NEW VEHICLE DETECTED...<br>> PLATE : ${busNo}<br>> TIME  : ${timeStr}<br>> STATUS: ${status}<br>> ROUTE : ${route || 'UNKNOWN'}`;
            }
            
            // Update Chart
            updateChart(timeObj.getHours());
            
            // Re-render
            renderRegistry();
            renderLogs();
            updateStats();
        }

        function updateChart(hour) {
            let slotIndex = Math.floor((hour - 6) / 2);
            if(slotIndex < 0) slotIndex = 0;
            if(slotIndex > 7) slotIndex = 7;
            chartSlots[slotIndex]++;
            renderChart();
        }

        function renderChart() {
            let max = Math.max(...chartSlots, 5);
            let html = "";
            let labels = ["6-8", "8-10", "10-12", "12-14", "14-16", "16-18", "18-20", "20-22"];
            for(let i=0; i<8; i++) {
                let h = Math.floor((chartSlots[i] / max) * 100);
                html += `<div class="bar" style="height: ${h}%"><span>${labels[i]}</span></div>`;
            }
            document.getElementById("bar-chart").innerHTML = html;
        }

        function simulateEntry() {
            let isMatched = Math.random() > 0.15; // 85% match chance
            let status = isMatched ? "MATCHED" : "UNKNOWN";
            let bus = isMatched 
                ? registry[Math.floor(Math.random()*registry.length)] 
                : { busNo: "TN" + Math.floor(10 + Math.random()*89) + "XX" + Math.floor(1000 + Math.random()*8999), route: "" };
            
            addEntry(bus.busNo, bus.route, "AUTO", status, new Date());
            showToast(`Detected vehicle: ${bus.busNo}`, status === "MATCHED" ? "green" : "orange");
        }

        function toggleAutoSim() {
            let btn = document.getElementById("auto-sim-btn");
            if(autoSimInterval) {
                clearInterval(autoSimInterval);
                autoSimInterval = null;
                btn.textContent = "Auto-Simulate: OFF";
                btn.classList.add("btn-outline");
                btn.classList.remove("btn-primary");
            } else {
                autoSimInterval = setInterval(simulateEntry, 30000);
                btn.textContent = "Auto-Simulate: ON";
                btn.classList.remove("btn-outline");
                btn.classList.add("btn-primary");
                showToast("Auto-simulation enabled (every 30s)", "green");
            }
        }

        // OCR Functions
        function startOcrSimulation() {
            let up = document.getElementById("ocr-upload");
            if(!up.files || up.files.length === 0) return;
            
            let cam = document.getElementById("cam-panel");
            cam.classList.add("processing");
            document.getElementById("cam-scanline").style.display = "block";
            
            let steps = document.querySelectorAll(".ocr-step-icon");
            steps.forEach(s => s.textContent = "⬜");
            document.getElementById("ocr-result").style.display = "none";
            
            let isMatched = Math.random() > 0.3;
            let bus = isMatched 
                ? registry[Math.floor(Math.random()*registry.length)] 
                : { busNo: "TN" + Math.floor(10 + Math.random()*89) + "ZZ" + Math.floor(1000 + Math.random()*8999), route: "" };
            
            setTimeout(()=> steps[0].textContent = "✅", 600);
            setTimeout(()=> steps[1].textContent = "✅", 1200);
            setTimeout(()=> steps[2].textContent = "✅", 1800);
            setTimeout(()=> steps[3].textContent = "✅", 2400);
            setTimeout(()=> {
                steps[4].textContent = "✅";
                document.getElementById("cam-scanline").style.display = "none";
                cam.classList.remove("processing");
                up.value = ""; // reset
                showOcrResult(bus, isMatched);
            }, 3000);
        }

        function showOcrResult(bus, isMatched) {
            let resBox = document.getElementById("ocr-result");
            resBox.style.display = "block";
            let conf = Math.floor(Math.random()*(99-88+1)) + 88;
            lastOcrResult = { busNo: bus.busNo, route: bus.route, isMatched: isMatched };
            
            document.getElementById("ocr-res-plate").textContent = bus.busNo;
            document.getElementById("ocr-res-conf").textContent = `Confidence: ${conf}%`;
            
            let statEl = document.getElementById("ocr-res-status");
            statEl.style.color = isMatched ? 'var(--accent)' : 'var(--warn)';
            statEl.textContent = isMatched ? `✓ MATCHED — ${bus.route}` : `✗ NOT IN REGISTRY`;
        }

        function logOcrEntry() {
            if(!lastOcrResult) return;
            addEntry(lastOcrResult.busNo, lastOcrResult.route, "OCR", lastOcrResult.isMatched ? "MATCHED" : "UNKNOWN", new Date());
            showToast("OCR entry logged successfully", "green");
            document.getElementById("ocr-result").style.display = "none";
            lastOcrResult = null;
        }

        // Registry Functions
        function renderRegistry() {
            let q = document.getElementById("reg-search").value.toLowerCase();
            let tb = document.getElementById("reg-tbody");
            tb.innerHTML = "";
            let fil = registry.filter(b => b.busNo.toLowerCase().includes(q) || b.route.toLowerCase().includes(q));
            document.getElementById("reg-count").textContent = `Total: ${fil.length}`;
            
            fil.forEach((b, i) => {
                let statBadge = b.status === "Arrived" ? "badge-green" : "badge-grey";
                tb.innerHTML += `
                    <tr>
                        <td>${i+1}</td>
                        <td class="mono-text" style="font-weight:600">${b.busNo}</td>
                        <td>${b.route}</td>
                        <td>${b.driver}</td>
                        <td>${b.cap}</td>
                        <td><span class="badge ${statBadge}">${b.status}</span></td>
                        <td><button class="btn btn-outline" style="color:var(--warn); border-color:var(--warn); padding: 5px 10px; font-size: 0.8rem;" onclick="removeBus('${b.busNo}')">Remove</button></td>
                    </tr>`;
            });
        }

        function removeBus(busNo) {
            if(confirm(`Are you sure you want to remove bus ${busNo}?`)) {
                let idx = registry.findIndex(b => b.busNo === busNo);
                if(idx > -1) {
                    registry.splice(idx, 1);
                    renderRegistry();
                    updateStats();
                    showToast(`Bus ${busNo} removed`, "orange");
                }
            }
        }

        function openModal() { document.getElementById("add-modal").style.display = "flex"; }
        function closeModal() { document.getElementById("add-modal").style.display = "none"; }
        
        function saveNewBus() {
            let busNo = document.getElementById("add-busNo").value.trim().toUpperCase();
            let route = document.getElementById("add-route").value.trim();
            let driver = document.getElementById("add-driver").value.trim();
            let cap = document.getElementById("add-cap").value;
            
            if(!busNo) return showToast("Bus Number is required!", "orange");
            if(registry.find(b => b.busNo === busNo)) return showToast("Bus Number already exists!", "orange");
            
            registry.push({ busNo, route, driver, cap, status: "Pending" });
            closeModal();
            renderRegistry();
            updateStats();
            showToast(`Bus ${busNo} added to registry`, "green");
            
            document.getElementById("add-busNo").value = "";
            document.getElementById("add-route").value = "";
            document.getElementById("add-driver").value = "";
            document.getElementById("add-cap").value = "40";
        }

        // Log Functions
        function renderLogs() {
            let q = document.getElementById("log-search").value.toLowerCase();
            let tb = document.getElementById("log-tbody");
            tb.innerHTML = "";
            let fil = logs.filter(l => l.busNo.toLowerCase().includes(q));
            
            fil.forEach((l, i) => {
                 let mb = l.method === "AUTO" ? "badge-blue" : "badge-grey";
                 let sb = l.status === "MATCHED" ? "badge-green" : "badge-red";
                 tb.innerHTML += `
                    <tr>
                        <td>${fil.length - i}</td>
                        <td class="mono-text" style="font-weight:600">${l.busNo}</td>
                        <td>${l.route || '-'}</td>
                        <td class="mono-text" style="font-size:0.85rem">${l.time}</td>
                        <td><span class="badge ${mb}">${l.method}</span></td>
                        <td><span class="badge ${sb}">${l.status}</span></td>
                    </tr>`;
            });
        }

        function clearLogs() {
            if(confirm("Are you sure you want to clear all log entries?")) {
                logs = [];
                renderLogs();
                document.getElementById("feed-list").innerHTML = '<div class="empty-state">Awaiting vehicle detection...</div>';
                chartSlots = [0,0,0,0,0,0,0,0];
                renderChart();
                updateStats();
                showToast("System log cleared", "orange");
            }
        }

        function exportCSV() {
            if(logs.length === 0) return showToast("No data to export", "orange");
            let csv = "ID,Bus Number,Route,Time,Method,Status\\n";
            logs.forEach((l, i) => {
                csv += `${logs.length - i},${l.busNo},"${l.route || ''}",${l.time},${l.method},${l.status}\\n`;
            });
            let blob = new Blob([csv], { type: 'text/csv' });
            let url = window.URL.createObjectURL(blob);
            let a = document.createElement('a');
            a.setAttribute('hidden', '');
            a.setAttribute('href', url);
            a.setAttribute('download', 'bus-entry-log.csv');
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
        }
    </script>
</body>
</html>
"""

if __name__ == '__main__':
    webview.create_window(
        title="BusVision Desktop",
        html=HTML_CONTENT,
        width=1280,
        height=820,
        resizable=True
    )
    webview.start()
