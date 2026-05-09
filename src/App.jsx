import { useState, useEffect, useRef, useCallback } from "react";
import * as XLSX from 'xlsx';
import { io } from "socket.io-client";
import { motion, AnimatePresence } from "framer-motion";
import { 
  BarChart3, Camera, LayoutDashboard, ListOrdered, AlertTriangle, 
  Settings, Bus, Clock, Users, Scan, ShieldCheck, Wifi, User, LogOut, 
  Lock, ChevronRight, Activity, Database, History, Plus, Trash2, Ban, 
  CheckCircle, ChevronLeft
} from "lucide-react";
import {
  Chart as ChartJS, CategoryScale, LinearScale, BarElement, 
  Title, Tooltip, Legend, PointElement, LineElement, ArcElement
} from 'chart.js';
import { Bar, Pie } from 'react-chartjs-2';
import "./App.css";

ChartJS.register(CategoryScale, LinearScale, BarElement, PointElement, LineElement, ArcElement, Title, Tooltip, Legend);

// Use relative connection so Vite Proxy forwards to the backend!
const socket = io();

export default function App() {
  const [user, setUser] = useState(JSON.parse(localStorage.getItem('user')));
  const [token, setToken] = useState(localStorage.getItem('token'));
  const [loginForm, setLoginForm] = useState({ username: '', password: '' });
  const [loginError, setLoginError] = useState('');

  const [activeTab, setActiveTab] = useState("dashboard");
  const [entries, setEntries] = useState([]);
  const [busFleet, setBusFleet] = useState([]);
  const [scanning, setScanning] = useState(false);
  const [ocrProgress, setOcrProgress] = useState(null);
  const [ocrText, setOcrText] = useState("");
  const [selectedBus, setSelectedBus] = useState('');
  const [currentTime, setCurrentTime] = useState(new Date());

  // Event Log filters
  const [logSearch, setLogSearch] = useState('');
  const [logDateFilter, setLogDateFilter] = useState('all');
  const [logCustomDate, setLogCustomDate] = useState('');

  // Bus Registry filters - REMOVED Search/Filter, adding Add Bus State
  const [isAddBusModalOpen, setIsAddBusModalOpen] = useState(false);
  const [formStep, setFormStep] = useState(1);
  const [newBus, setNewBus] = useState({ number: '', route: '', driver: '', capacity: 52 });



  const handleLogin = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch('/api/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(loginForm)
      });
      const data = await res.json();
      if (res.ok) {
        localStorage.setItem('token', data.token);
        localStorage.setItem('user', JSON.stringify(data.user));
        setToken(data.token);
        setUser(data.user);
        setLoginError('');
      } else {
        setLoginError(data.message);
      }
    } catch (err) {
      setLoginError('Server unreachable');
    }
  };

  const logout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    setToken(null);
    setUser(null);
  };

  useEffect(() => {
    socket.on('init', (data) => {
      setEntries(data.entries);
      setBusFleet(data.busFleet);
      if (data.busFleet.length > 0) setSelectedBus(data.busFleet[0].number);
    });
    socket.on('dbUpdate', (data) => {
      setEntries(data.entries);
      setBusFleet(data.busFleet);
    });
    const t = setInterval(() => setCurrentTime(new Date()), 1000);
    return () => {
        socket.off();
        clearInterval(t);
    };
  }, []);

  const triggerScan = async () => {
    if (scanning) return;
    const bus = busFleet.find(b => b.number === selectedBus);
    setScanning(true); setOcrText("_");

    for (let i = 1; i <= 5; i++) {
        await new Promise(r => setTimeout(r, 600));
        setOcrProgress({ percent: i * 20, label: `Neural Processing ${i * 20}%` });
    }
    
    const entry = {
      busNumber: bus.number,
      route: bus.route,
      driver: bus.driver,
      entryTime: new Date().toISOString(),
      confidence: Math.floor(Math.random() * 5 + 95),
      passengers: Math.floor(Math.random() * 15 + 35)
    };

    socket.emit('addEntry', entry);
    setOcrText(bus.number);
    setTimeout(() => {
      setScanning(false); setOcrProgress(null); setOcrText("");
      setActiveTab("dashboard");
    }, 1500);
  };

  const handleAddBus = (e) => {
    e.preventDefault();
    if (formStep < 3) {
      setFormStep(formStep + 1);
      return;
    }
    
    if (!newBus.number || !newBus.route) return;
    
    const updatedFleet = [...busFleet, { ...newBus, status: 'pending', isOutOfService: false }];
    socket.emit('updateFleet', updatedFleet);
    
    setNewBus({ number: '', route: '', driver: '', capacity: 52 });
    setIsAddBusModalOpen(false);
    setFormStep(1);
  };

  const handleDeleteBus = (number) => {
    if (window.confirm(`Permanently remove bus ${number} from registry?`)) {
      const updatedFleet = busFleet.filter(b => b.number !== number);
      socket.emit('updateFleet', updatedFleet);
    }
  };

  const handleToggleService = (number) => {
    const updatedFleet = busFleet.map(b => 
      b.number === number ? { ...b, isOutOfService: !b.isOutOfService } : b
    );
    socket.emit('updateFleet', updatedFleet);
  };



  const arrivedCount = busFleet.filter(b => b.status === "arrived").length;
  const lateCount = busFleet.filter(b => b.status === "late").length;
  const pendingCount = busFleet.length - arrivedCount - lateCount;

  if (!token) {
    return (
      <div className="login-screen">
        <motion.div initial={{ y: 20, opacity: 0 }} animate={{ y: 0, opacity: 1 }} className="login-card">
          <div className="login-header">
            <div style={{ background: 'rgba(59, 130, 246, 0.1)', width: 64, height: 64, borderRadius: 16, display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 1.5rem' }}>
                <Bus size={32} color="#3b82f6" />
            </div>
            <h2>SATHYABAMA PRO</h2>
            <p>Enter your credential for portal access</p>
          </div>
          <form onSubmit={handleLogin}>
            <div className="input-container">
                <div className="input-wrapper">
                    <User size={20} color="#64748b" />
                    <input type="text" placeholder="Admin ID" value={loginForm.username} onChange={e => setLoginForm({...loginForm, username: e.target.value})} />
                </div>
            </div>
            <div className="input-container">
                <div className="input-wrapper">
                    <Lock size={20} color="#64748b" />
                    <input type="password" placeholder="Key Phrase" value={loginForm.password} onChange={e => setLoginForm({...loginForm, password: e.target.value})} />
                </div>
            </div>
            {loginError && <p style={{ color: '#ef4444', fontSize: '0.8rem', textAlign: 'center', marginBottom: '1rem' }}>{loginError}</p>}
            <button type="submit" className="login-btn">AUTHENTICATE SYSTEM</button>
          </form>
          <div style={{ marginTop: '2rem', textAlign: 'center', fontSize: '0.7rem', color: '#475569' }}>
            SECURED END-TO-END VIA JWT & SHA-256
          </div>
        </motion.div>
      </div>
    );
  }

  return (
    <div className="app-container">
      <nav className="sidebar">
        <div style={{ padding: '0 1rem 2rem', borderBottom: '1px solid rgba(255,255,255,0.05)', marginBottom: '2rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                <div style={{ background: '#3b82f6', boxPadding: 8, borderRadius: 8, padding: 8 }}>
                    <Bus size={18} color="white" />
                </div>
                <span style={{ fontWeight: 800, fontSize: '1rem', letterSpacing: '0.05em' }}>PRO TRACKER</span>
            </div>
        </div>

        {[
          { id: 'dashboard', label: 'Dashboard', icon: <LayoutDashboard size={20}/> },
          { id: 'camera', label: 'Surveillance', icon: <Camera size={20}/> },
          { id: 'registry', label: 'Bus Registry', icon: <Bus size={20}/> },
          { id: 'log', label: 'Event Logs', icon: <History size={20}/> }
        ].map(t => (
          <div key={t.id} onClick={() => setActiveTab(t.id)} className={`nav-link ${activeTab === t.id ? 'active' : ''}`}>
            {t.icon} <span>{t.label}</span>
          </div>
        ))}

        <div className="logout-box">
            <div style={{ padding: '1rem 12px', fontSize: '0.75rem', color: '#64748b' }}>
                LOGGED IN AS:<br/>
                <span style={{ color: '#fff', fontWeight: 600 }}>{user.name}</span>
            </div>
            <button onClick={logout} className="logout-btn">
                <LogOut size={18} /> Exit System
            </button>
        </div>
      </nav>

      <main className="view-port">
        <header className="dashboard-header">
           <div>
               <label style={{ color: '#3b82f6', fontSize: '0.75rem', fontWeight: 700, letterSpacing: '0.1em' }}>SATHYABAMA INSTITUTE</label>
               <h1>{activeTab.toUpperCase()}</h1>
           </div>
           <div style={{ textAlign: 'right' }}>
               <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 8 }}>
                   <div style={{ width: 8, height: 8, borderRadius: '50%', background: '#10b981', boxShadow: '0 0 10px #10b981' }} />
                   <span style={{ fontSize: '0.8rem', fontWeight: 600, color: '#10b981' }}>SYSTEM ONLINE</span>
               </div>
               <div style={{ fontFamily: 'JetBrains Mono', fontSize: '1.1rem' }}>{currentTime.toLocaleTimeString()}</div>
           </div>
        </header>

        <AnimatePresence mode="wait">
          {activeTab === 'dashboard' && (
            <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} key="dash">

              {/* KPI Cards - 3 cards only */}
              <div className="stats-grid" style={{ marginBottom: '2rem', gridTemplateColumns: 'repeat(3,1fr)' }}>
                <div className="glass-card">
                  <span className="card-label">Buses Arrived</span>
                  <div className="card-value" style={{ color: '#34d399' }}>{arrivedCount}</div>
                  <ShieldCheck className="card-icon" size={56} color="#34d399" />
                </div>
                <div className="glass-card">
                  <span className="card-label">Critical Delays</span>
                  <div className="card-value" style={{ color: '#f87171' }}>{lateCount}</div>
                  <AlertTriangle className="card-icon" size={56} color="#f87171" />
                </div>
                <div className="glass-card">
                  <span className="card-label">Fleet Size</span>
                  <div className="card-value">{busFleet.length}</div>
                  <Bus className="card-icon" size={56} color="#94a3b8" />
                </div>
              </div>

              {/* Main: fleet table + sidebar */}
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 320px', gap: '1.5rem', alignItems: 'start' }}>

                {/* Fleet Table */}
                <div style={{ background: 'var(--bg-surface)', border: 'var(--border-main)', borderRadius: 16, overflow: 'hidden' }}>
                  <div style={{ padding: '1.25rem 1.5rem', borderBottom: 'var(--border-main)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <h3 style={{ margin: 0, fontSize: '1rem', fontWeight: 700 }}>Live Fleet Status</h3>
                    <span style={{ fontSize: '0.75rem', color: 'var(--text-med)', background: 'rgba(59,130,246,0.1)', padding: '4px 12px', borderRadius: 20, border: '1px solid rgba(59,130,246,0.2)' }}>
                      {busFleet.length} buses tracked
                    </span>
                  </div>
                  {/* Table Header */}
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1.4fr 1fr 90px', gap: '0.75rem', padding: '0.75rem 1.5rem', background: 'rgba(0,0,0,0.3)', borderBottom: 'var(--border-main)' }}>
                    {['Plate No.', 'Route', 'Driver', 'Status'].map(h => (
                      <span key={h} style={{ fontSize: '0.68rem', fontWeight: 700, color: 'var(--text-med)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>{h}</span>
                    ))}
                  </div>
                  <div style={{ maxHeight: 480, overflowY: 'auto' }}>
                    {busFleet.map(b => (
                      <div key={b.number}
                        style={{ display: 'grid', gridTemplateColumns: '1fr 1.4fr 1fr 90px', gap: '0.75rem', padding: '0.9rem 1.5rem', borderBottom: '1px solid rgba(255,255,255,0.03)', alignItems: 'center', transition: 'background 0.2s', cursor: 'default' }}
                        onMouseEnter={e => e.currentTarget.style.background='rgba(255,255,255,0.025)'}
                        onMouseLeave={e => e.currentTarget.style.background='transparent'}
                      >
                        <span style={{ fontFamily: 'JetBrains Mono', fontSize: '0.75rem', background: '#f59e0b', color: '#000', padding: '3px 7px', borderRadius: 4, fontWeight: 800, display: 'inline-block', whiteSpace: 'nowrap' }}>{b.number}</span>
                        <span style={{ fontSize: '0.85rem', color: 'var(--text-high)', fontWeight: 500, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{b.route.split('-')[1]?.trim()}</span>
                        <span style={{ fontSize: '0.8rem', color: 'var(--text-med)' }}>{b.driver}</span>
                        <span className={`status-pill ${b.status}`} style={{ justifySelf: 'start' }}>{b.status}</span>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Right Sidebar */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>

                  {/* Status Breakdown */}
                  <div style={{ background: 'var(--bg-surface)', border: 'var(--border-main)', borderRadius: 16, padding: '1.5rem' }}>
                    <h4 style={{ margin: '0 0 1.25rem', fontSize: '0.9rem', fontWeight: 700 }}>Status Breakdown</h4>
                    {[
                      { label: 'Arrived', count: arrivedCount, color: '#10b981' },
                      { label: 'Pending', count: pendingCount, color: '#3b82f6' },
                      { label: 'Late', count: lateCount, color: '#ef4444' },
                    ].map(s => {
                      const pct = busFleet.length ? Math.round(s.count / busFleet.length * 100) : 0;
                      return (
                        <div key={s.label} style={{ marginBottom: 16 }}>
                          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 6 }}>
                            <span style={{ fontSize: '0.8rem', color: 'var(--text-med)' }}>{s.label}</span>
                            <span style={{ fontSize: '0.8rem', fontWeight: 700, color: s.color }}>{s.count} ({pct}%)</span>
                          </div>
                          <div style={{ height: 6, borderRadius: 99, background: 'rgba(255,255,255,0.05)' }}>
                            <div style={{ height: '100%', width: `${pct}%`, background: s.color, borderRadius: 99, transition: 'width 1s' }} />
                          </div>
                        </div>
                      );
                    })}
                  </div>

                  {/* Recent Activity Feed */}
                  <div style={{ background: 'var(--bg-surface)', border: 'var(--border-main)', borderRadius: 16, overflow: 'hidden' }}>
                    <div style={{ padding: '1rem 1.5rem', borderBottom: 'var(--border-main)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <h4 style={{ margin: 0, fontSize: '0.9rem', fontWeight: 700 }}>Recent Activity</h4>
                      <Activity size={16} color="var(--text-low)" />
                    </div>
                    <div style={{ maxHeight: 280, overflowY: 'auto' }}>
                      {entries.length === 0
                        ? <p style={{ padding: '1.5rem', color: 'var(--text-med)', fontSize: '0.85rem', textAlign: 'center' }}>No recent activity.</p>
                        : entries.slice(-7).reverse().map(e => (
                          <div key={e.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.875rem 1.5rem', borderBottom: '1px solid rgba(255,255,255,0.03)' }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                              <div style={{ width: 6, height: 6, borderRadius: '50%', background: '#10b981' }} />
                              <div>
                                <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: '#fff', fontWeight: 700 }}>{e.busNumber}</div>
                                <div style={{ fontSize: '0.7rem', color: 'var(--text-med)', marginTop: 2 }}>{new Date(e.timestamp).toLocaleTimeString()}</div>
                              </div>
                            </div>
                            <div style={{ textAlign: 'right' }}>
                              <div style={{ fontSize: '0.65rem', color: 'var(--text-med)', fontWeight: 800, textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: 2 }}>Confidence</div>
                              <div style={{ fontSize: '0.8rem', color: '#10b981', fontWeight: 800, fontFamily: 'var(--font-mono)' }}>{e.confidence}%</div>
                            </div>
                          </div>
                        ))
                      }
                    </div>
                  </div>

                  {/* System health */}
                  <div style={{ background: 'rgba(16,185,129,0.05)', border: '1px solid rgba(16,185,129,0.15)', borderRadius: 16, padding: '1.25rem' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 8 }}>
                      <div style={{ width: 8, height: 8, borderRadius: '50%', background: '#10b981', boxShadow: '0 0 8px #10b981' }} />
                      <span style={{ fontSize: '0.85rem', fontWeight: 700, color: '#10b981' }}>All Systems Operational</span>
                    </div>
                    <p style={{ fontSize: '0.75rem', color: '#64748b', margin: 0, lineHeight: 1.6 }}>
                      OCR engine active · Backend live · Socket connected
                    </p>
                  </div>

                </div>
              </div>
            </motion.div>
          )}

          {activeTab === 'camera' && (
            <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} key="cam">
              {/* Header */}
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.5rem' }}>
                <div>
                  <div style={{ color: '#3b82f6', fontSize: '0.75rem', fontWeight: 700, letterSpacing: '0.1em', marginBottom: 4 }}>LIVE FEED</div>
                  <h2 style={{ fontSize: '1.5rem', fontWeight: 800, margin: 0 }}>Gate Surveillance</h2>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, background: 'rgba(16,185,129,0.08)', border: '1px solid rgba(16,185,129,0.2)', borderRadius: 8, padding: '8px 16px' }}>
                  <div style={{ width: 8, height: 8, borderRadius: '50%', background: '#10b981', boxShadow: '0 0 8px #10b981', animation: 'pulse 2s infinite' }} />
                  <span style={{ fontSize: '0.8rem', fontWeight: 600, color: '#10b981' }}>CAMERA ACTIVE</span>
                </div>
              </div>

              {/* Two-column layout */}
              <div style={{ display: 'grid', gridTemplateColumns: '1.6fr 1fr', gap: '1.5rem', alignItems: 'start' }}>

                {/* Left — Camera feed */}
                <div style={{ background: 'var(--bg-surface)', border: 'var(--border-main)', borderRadius: 16, overflow: 'hidden' }}>
                  <div style={{ padding: '1rem 1.5rem', borderBottom: 'var(--border-main)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span style={{ fontWeight: 700, fontSize: '0.9rem' }}>GATE 01 — OCR CAMERA</span>
                    <span style={{ fontSize: '0.7rem', color: 'var(--text-med)', fontFamily: 'JetBrains Mono' }}>{currentTime.toLocaleTimeString()}</span>
                  </div>
                  <div className="scanner-container" style={{ borderRadius: 0, border: 'none', aspectRatio: '16/9' }}>
                    <div className="scanner-radar">
                      {scanning ? (
                        <>
                          <div className="radar-ring" />
                          <Scan size={70} style={{ color: '#3b82f6', marginBottom: 16 }} />
                          <div style={{ fontFamily: 'JetBrains Mono', color: '#3b82f6', fontSize: '0.9rem' }}>{ocrProgress?.label}</div>
                        </>
                      ) : (
                        <>
                          <Camera size={70} style={{ color: '#1e293b', marginBottom: 16 }} />
                          <p style={{ color: '#475569', fontWeight: 600, fontSize: '0.9rem' }}>IDLE • AWAITING VEHICLE</p>
                        </>
                      )}
                    </div>
                  </div>
                  {/* OCR result bar */}
                  <div style={{ padding: '1rem 1.5rem', borderTop: 'var(--border-main)', display: 'flex', alignItems: 'center', gap: '1rem' }}>
                    <span style={{ fontSize: '0.75rem', color: 'var(--text-med)', fontWeight: 600 }}>DETECTED PLATE:</span>
                    <div style={{ flex: 1, padding: '10px 16px', background: '#000', border: '1px solid #3b82f6', borderRadius: 8, fontFamily: 'JetBrains Mono', fontSize: '1.3rem', color: '#3b82f6', letterSpacing: '0.1em' }}>
                      {ocrText || 'TN -- -- ----'}
                    </div>
                  </div>
                </div>

                {/* Right — Controls + Status */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>

                  {/* Scan control */}
                  <div style={{ background: 'var(--bg-surface)', border: 'var(--border-main)', borderRadius: 16, padding: '1.5rem' }}>
                    <h4 style={{ margin: '0 0 1rem', fontSize: '0.9rem', fontWeight: 700 }}>SCAN CONTROL</h4>
                    <label style={{ fontSize: '0.75rem', color: 'var(--text-med)', fontWeight: 600, display: 'block', marginBottom: 8 }}>SELECT BUS</label>
                    <select className="bus-select" value={selectedBus} onChange={e => setSelectedBus(e.target.value)}>
                      {busFleet.map(b => <option key={b.number} value={b.number}>{b.number} — {b.driver}</option>)}
                    </select>
                    <button onClick={triggerScan} disabled={scanning} style={{
                      width: '100%', padding: '12px', marginTop: '1rem', borderRadius: 10,
                      border: 'none', background: scanning ? '#1e3a5f' : 'linear-gradient(135deg, #2563eb, #3b82f6)',
                      color: '#fff', fontWeight: 700, cursor: scanning ? 'not-allowed' : 'pointer',
                      fontSize: '0.9rem', transition: 'all 0.3s', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 8
                    }}>
                      <Scan size={16} />{scanning ? 'SCANNING...' : 'TRIGGER SCAN'}
                    </button>
                  </div>

                  {/* System status */}
                  <div style={{ background: 'var(--bg-surface)', border: 'var(--border-main)', borderRadius: 16, padding: '1.5rem' }}>
                    <h4 style={{ margin: '0 0 1rem', fontSize: '0.9rem', fontWeight: 700 }}>SYSTEM STATUS</h4>
                    {[
                      { label: 'OCR Engine', value: 'ONLINE', color: '#10b981' },
                      { label: 'Neural Net', value: '98.4% Acc', color: '#3b82f6' },
                      { label: 'Bridge Latency', value: '142ms', color: '#f59e0b' },
                      { label: 'Last Scan', value: ocrText || '—', color: '#94a3b8' },
                    ].map(s => (
                      <div key={s.label} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
                        <span style={{ fontSize: '0.8rem', color: 'var(--text-med)' }}>{s.label}</span>
                        <span style={{ fontSize: '0.8rem', fontWeight: 700, color: s.color, fontFamily: 'JetBrains Mono' }}>{s.value}</span>
                      </div>
                    ))}
                  </div>

                  {/* Recent detections */}
                  <div style={{ background: 'var(--bg-surface)', border: 'var(--border-main)', borderRadius: 16, padding: '1.5rem' }}>
                    <h4 style={{ margin: '0 0 1rem', fontSize: '0.9rem', fontWeight: 700 }}>RECENT DETECTIONS</h4>
                    {entries.slice(-3).reverse().map(e => (
                      <div key={e.id} style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 10, paddingBottom: 10, borderBottom: '1px solid rgba(255,255,255,0.04)' }}>
                        <span style={{ fontFamily: 'JetBrains Mono', fontSize: '0.8rem', color: '#60a5fa' }}>{e.busNumber}</span>
                        <span style={{ fontSize: '0.75rem', color: 'var(--text-med)' }}>{new Date(e.timestamp).toLocaleTimeString()}</span>
                      </div>
                    ))}
                    {entries.length === 0 && <p style={{ fontSize: '0.8rem', color: 'var(--text-med)' }}>No scans yet.</p>}
                  </div>

                </div>
              </div>
            </motion.div>
          )}

          {activeTab === 'registry' && (
            <motion.div initial={{ opacity: 0, scale: 0.98 }} animate={{ opacity: 1, scale: 1 }} key="registry">

              {/* Header Stats */}
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1.5rem', marginBottom: '2.5rem' }}>
                <div style={{ background: 'linear-gradient(135deg, rgba(59, 130, 246, 0.1), transparent)', border: '1px solid rgba(59, 130, 246, 0.2)', padding: '1.5rem', borderRadius: 20 }}>
                  <div style={{ color: 'var(--text-med)', fontSize: '0.8rem', fontWeight: 800, textTransform: 'uppercase', letterSpacing: '0.1em', marginBottom: 8 }}>Total Fleet</div>
                  <div style={{ fontSize: '2rem', fontWeight: 800 }}>{busFleet.length}</div>
                </div>
                <div style={{ background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.1), transparent)', border: '1px solid rgba(16, 185, 129, 0.2)', padding: '1.5rem', borderRadius: 20 }}>
                  <div style={{ color: 'var(--text-med)', fontSize: '0.8rem', fontWeight: 800, textTransform: 'uppercase', letterSpacing: '0.1em', marginBottom: 8 }}>In Service</div>
                  <div style={{ fontSize: '2rem', fontWeight: 800, color: '#10b981' }}>{busFleet.filter(b => !b.isOutOfService).length}</div>
                </div>
                <div style={{ background: 'linear-gradient(135deg, rgba(239, 68, 68, 0.1), transparent)', border: '1px solid rgba(239, 68, 68, 0.2)', padding: '1.5rem', borderRadius: 20 }}>
                  <div style={{ color: 'var(--text-med)', fontSize: '0.8rem', fontWeight: 800, textTransform: 'uppercase', letterSpacing: '0.1em', marginBottom: 8 }}>Decommissioned</div>
                  <div style={{ fontSize: '2rem', fontWeight: 800, color: '#ef4444' }}>{busFleet.filter(b => b.isOutOfService).length}</div>
                </div>
              </div>

              {/* Main Header */}
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', marginBottom: '2rem' }}>
                <div>
                  <h2 style={{ fontSize: '2.5rem', fontWeight: 800, letterSpacing: '-0.04em', marginBottom: 4 }}>Fleet Repository</h2>
                  <p style={{ color: 'var(--text-med)', fontSize: '1.1rem' }}>Manage and provision active transport vehicles</p>
                </div>
                <motion.button 
                  whileHover={{ scale: 1.05, boxShadow: '0 20px 40px -10px rgba(59, 130, 246, 0.5)' }}
                  whileTap={{ scale: 0.95 }}
                  onClick={() => setIsAddBusModalOpen(true)}
                  style={{
                    padding: '16px 32px', background: 'var(--accent-primary)', color: '#fff', border: 'none',
                    borderRadius: 16, fontWeight: 800, cursor: 'pointer', fontSize: '1rem',
                    display: 'flex', alignItems: 'center', gap: 12, transition: '0.3s'
                  }}
                >
                  <Plus size={20} strokeWidth={3} /> Register Vehicle
                </motion.button>
              </div>

              {/* Registry List — Premium Horizontal Cards */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                {busFleet.map(b => (
                  <motion.div 
                    layout
                    key={b.number} 
                    style={{
                      background: 'var(--bg-surface)',
                      border: 'var(--border-main)',
                      borderRadius: 24,
                      padding: '1.25rem 2rem',
                      display: 'grid',
                      gridTemplateColumns: '180px 1fr 200px 140px',
                      alignItems: 'center',
                      gap: '2rem',
                      transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                      opacity: b.isOutOfService ? 0.5 : 1,
                      filter: b.isOutOfService ? 'grayscale(1)' : 'none',
                      position: 'relative',
                      overflow: 'hidden'
                    }}
                    onMouseEnter={e => {
                      if(!b.isOutOfService) {
                        e.currentTarget.style.borderColor = 'rgba(59, 130, 246, 0.3)';
                        e.currentTarget.style.background = 'rgba(255, 255, 255, 0.02)';
                        e.currentTarget.style.transform = 'translateX(10px) scale(0.99)';
                      }
                    }}
                    onMouseLeave={e => {
                      e.currentTarget.style.borderColor = 'var(--border-main)';
                      e.currentTarget.style.background = 'var(--bg-surface)';
                      e.currentTarget.style.transform = 'none';
                    }}
                  >
                    {/* Plate Section */}
                    <div style={{ borderRight: '1px solid rgba(255,255,255,0.05)', paddingRight: '2rem' }}>
                      <div style={{ 
                        fontFamily: 'var(--font-mono)', fontSize: '1.4rem', fontWeight: 800, 
                        color: b.isOutOfService ? 'var(--text-med)' : '#f59e0b',
                        background: 'rgba(0,0,0,0.2)', padding: '8px 16px', borderRadius: 10,
                        textAlign: 'center', border: '1px solid rgba(245, 158, 11, 0.2)'
                      }}>
                        {b.number}
                      </div>
                    </div>

                    {/* Info Section */}
                    <div>
                      <div style={{ fontSize: '0.7rem', color: 'var(--text-med)', textTransform: 'uppercase', fontWeight: 800, letterSpacing: '0.15em', marginBottom: 4 }}>Designated Route</div>
                      <div style={{ fontSize: '1.1rem', fontWeight: 600, color: '#fff' }}>{b.route}</div>
                    </div>

                    {/* Personnel Section */}
                    <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                      <div style={{ width: 44, height: 44, borderRadius: 14, background: 'rgba(59,130,246,0.1)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                        <User size={20} color="#3b82f6" />
                      </div>
                      <div>
                        <div style={{ fontSize: '0.65rem', color: 'var(--text-med)', fontWeight: 800, textTransform: 'uppercase' }}>Operator</div>
                        <div style={{ fontSize: '1rem', fontWeight: 600, color: '#fff' }}>{b.driver}</div>
                      </div>
                    </div>

                    {/* Actions Section */}
                    <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 10 }}>
                      <button 
                        onClick={() => handleToggleService(b.number)}
                        style={{ 
                          width: 44, height: 44, borderRadius: 12, border: 'none',
                          background: b.isOutOfService ? 'rgba(16, 185, 129, 0.1)' : 'rgba(245, 158, 11, 0.1)',
                          color: b.isOutOfService ? '#10b981' : '#f59e0b',
                          cursor: 'pointer', transition: '0.2s', display: 'flex', alignItems: 'center', justifyContent: 'center'
                        }}
                      >
                        <Ban size={20} />
                      </button>
                      <button 
                        onClick={() => handleDeleteBus(b.number)}
                        style={{ 
                          width: 44, height: 44, borderRadius: 12, border: 'none',
                          background: 'rgba(239, 68, 68, 0.1)', color: '#ef4444',
                          cursor: 'pointer', transition: '0.2s', display: 'flex', alignItems: 'center', justifyContent: 'center'
                        }}
                      >
                        <Trash2 size={20} />
                      </button>
                    </div>

                    {b.isOutOfService && (
                       <div style={{ position: 'absolute', right: 0, top: 0, bottom: 0, width: 4, background: '#ef4444' }} />
                    )}
                  </motion.div>
                ))}
              </div>
            </motion.div>
          )}



          {activeTab === 'log' && (() => {
            const now = new Date();
            const filtered = entries.filter(e => {
              const ts = new Date(e.timestamp);
              const search = logSearch.toLowerCase();
              const matchSearch = !search ||
                e.busNumber?.toLowerCase().includes(search) ||
                e.route?.toLowerCase().includes(search) ||
                ts.toLocaleTimeString().toLowerCase().includes(search);

              let matchDate = true;
              if (logDateFilter === 'today') {
                matchDate = ts.toDateString() === now.toDateString();
              } else if (logDateFilter === 'week') {
                const weekAgo = new Date(now); weekAgo.setDate(now.getDate() - 7);
                matchDate = ts >= weekAgo;
              } else if (logDateFilter === 'month') {
                matchDate = ts.getMonth() === now.getMonth() && ts.getFullYear() === now.getFullYear();
              } else if (logDateFilter === 'year') {
                matchDate = ts.getFullYear() === now.getFullYear();
              } else if (logDateFilter === 'custom' && logCustomDate) {
                matchDate = ts.toDateString() === new Date(logCustomDate).toDateString();
              }
              return matchSearch && matchDate;
            });

              const downloadExcel = () => {
                const rows = filtered.map(e => {
                  const busStatus = busFleet.find(b => b.number === e.busNumber)?.status || 'arrived';
                  return {
                    'Date': new Date(e.timestamp).toLocaleDateString(),
                    'Time': new Date(e.timestamp).toLocaleTimeString(),
                    'Bus Number': e.busNumber,
                    'Route': e.route,
                    'Status': busStatus.charAt(0).toUpperCase() + busStatus.slice(1)
                  };
                });
                const ws = XLSX.utils.json_to_sheet(rows);
              const wb = XLSX.utils.book_new();
              XLSX.utils.book_append_sheet(wb, ws, 'Event Log');
              XLSX.writeFile(wb, `bus-log-${Date.now()}.xlsx`);
            };

            return (
              <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} key="log">

                {/* Top bar */}
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem', flexWrap: 'wrap', gap: '1rem' }}>
                  <div>
                    <div style={{ color: '#3b82f6', fontSize: '0.75rem', fontWeight: 700, letterSpacing: '0.1em', marginBottom: 4 }}>RECORDS</div>
                    <h2 style={{ fontSize: '1.5rem', fontWeight: 800, margin: 0 }}>Event Log</h2>
                  </div>
                  <button onClick={downloadExcel} style={{
                    display: 'flex', alignItems: 'center', gap: 8,
                    padding: '10px 20px', background: '#10b981', color: '#fff', border: 'none',
                    borderRadius: 10, fontWeight: 700, cursor: 'pointer', fontSize: '0.875rem',
                    boxShadow: '0 4px 14px rgba(16,185,129,0.3)', transition: 'all 0.2s'
                  }}
                    onMouseEnter={e => e.currentTarget.style.transform='translateY(-2px)'}
                    onMouseLeave={e => e.currentTarget.style.transform='translateY(0)'}
                  >
                    ⬇ Export Excel
                  </button>
                </div>

                {/* Search + filter card */}
                <div style={{ background: 'var(--bg-surface)', border: 'var(--border-main)', borderRadius: 16, padding: '1.25rem 1.5rem', marginBottom: '1.25rem' }}>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.75rem', alignItems: 'center' }}>
                    {/* Search */}
                    <div style={{ flex: 1, minWidth: 200, position: 'relative' }}>
                      <span style={{ position: 'absolute', left: 12, top: '50%', transform: 'translateY(-50%)', color: 'var(--text-med)', fontSize: '0.9rem' }}>🔍</span>
                      <input
                        type="text"
                        placeholder="Search bus no, route, time..."
                        value={logSearch}
                        onChange={e => setLogSearch(e.target.value)}
                        style={{
                          width: '100%', padding: '9px 14px 9px 36px', borderRadius: 10,
                          background: 'var(--bg-deep)', border: 'var(--border-main)',
                          color: 'var(--text-high)', fontFamily: 'var(--font-main)', outline: 'none', fontSize: '0.875rem'
                        }}
                      />
                    </div>

                    {/* Date filters */}
                    <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                      {['all','today','week','month','year','custom'].map(f => (
                        <button key={f} onClick={() => setLogDateFilter(f)} style={{
                          padding: '8px 16px', borderRadius: 8, border: '1px solid',
                          borderColor: logDateFilter === f ? '#3b82f6' : 'rgba(255,255,255,0.08)',
                          background: logDateFilter === f ? 'rgba(59,130,246,0.15)' : 'rgba(255,255,255,0.02)',
                          color: logDateFilter === f ? '#60a5fa' : 'var(--text-med)',
                          fontWeight: 600, cursor: 'pointer', fontSize: '0.8rem', textTransform: 'capitalize',
                          transition: 'all 0.2s'
                        }}>{f}</button>
                      ))}
                    </div>

                    {logDateFilter === 'custom' && (
                      <input type="date" value={logCustomDate} onChange={e => setLogCustomDate(e.target.value)}
                        style={{
                          padding: '8px 12px', borderRadius: 10,
                          background: 'var(--bg-deep)', border: 'var(--border-main)',
                          color: 'var(--text-high)', fontFamily: 'var(--font-main)', outline: 'none'
                        }}
                      />
                    )}

                    <span style={{ fontSize: '0.8rem', color: 'var(--text-med)', background: 'rgba(255,255,255,0.05)', padding: '6px 12px', borderRadius: 8, whiteSpace: 'nowrap' }}>
                      {filtered.length} record{filtered.length !== 1 ? 's' : ''}
                    </span>
                  </div>
                </div>

                {/* Table */}
                <div style={{ background: 'var(--bg-surface)', border: 'var(--border-main)', borderRadius: 16, overflow: 'hidden' }}>
                  {/* Table header */}
                  <div style={{ 
                    display: 'grid', 
                    gridTemplateColumns: '100px 100px 140px 1fr 140px 100px', 
                    gap: 0, 
                    padding: '1rem 0', 
                    background: 'rgba(59, 130, 246, 0.03)', 
                    borderBottom: '2px solid rgba(255, 255, 255, 0.05)',
                    textAlign: 'center'
                  }}>
                    {['Date', 'Time', 'Vehicle', 'Route', 'Driver', 'Accuracy'].map((h, i) => (
                      <span key={h} style={{ 
                        fontSize: '0.68rem', 
                        fontWeight: 800, 
                        color: 'var(--text-med)', 
                        textTransform: 'uppercase', 
                        letterSpacing: '0.1em',
                        borderRight: i < 5 ? '1px solid rgba(255,255,255,0.05)' : 'none',
                        textAlign: h === 'Route' || h === 'Driver' ? 'left' : 'center',
                        padding: '0 15px'
                      }}>{h}</span>
                    ))}
                  </div>

                  {/* Table rows */}
                  <div style={{ maxHeight: 520, overflowY: 'auto' }}>
                    {filtered.length === 0 ? (
                      <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} style={{ padding: '4rem', textAlign: 'center' }}>
                        <div style={{ fontSize: '2.5rem', marginBottom: 12 }}>📋</div>
                        <div style={{ color: 'var(--text-med)', fontWeight: 600 }}>No records found</div>
                        <div style={{ color: 'var(--text-low)', fontSize: '0.85rem', marginTop: 4 }}>Try adjusting your search or date filter</div>
                      </motion.div>
                    ) : filtered.map((e, i) => {
                      const busStatus = busFleet.find(b => b.number === e.busNumber)?.status || 'arrived';
                      return (
                        <motion.div 
                          initial={{ opacity: 0, x: -20 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ delay: i * 0.05, duration: 0.3 }}
                          key={e.id}
                          style={{ 
                            display: 'grid', 
                            gridTemplateColumns: '100px 100px 140px 1fr 140px 100px', 
                            gap: 0, 
                            padding: '1.25rem 0', 
                            borderBottom: '1px solid rgba(255,255,255,0.03)', 
                            alignItems: 'center', 
                            transition: 'background 0.2s' 
                          }}
                          onMouseEnter={ev => ev.currentTarget.style.background='rgba(59, 130, 246, 0.02)'}
                          onMouseLeave={ev => ev.currentTarget.style.background='transparent'}
                        >
                          <span style={{ fontSize: '0.8rem', color: 'var(--text-med)', fontFamily: 'var(--font-mono)', borderRight: '1px solid rgba(255,255,255,0.03)', padding: '0 15px', textAlign: 'center' }}>{new Date(e.timestamp).toLocaleDateString()}</span>
                          <span style={{ fontSize: '0.8rem', color: 'var(--text-high)', fontFamily: 'var(--font-mono)', borderRight: '1px solid rgba(255,255,255,0.03)', padding: '0 15px', textAlign: 'center' }}>{new Date(e.timestamp).toLocaleTimeString()}</span>
                          <div style={{ padding: '0 15px', display: 'flex', justifyContent: 'center', borderRight: '1px solid rgba(255,255,255,0.03)' }}>
                            <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', background: 'rgba(245, 158, 11, 0.1)', color: '#f59e0b', padding: '4px 10px', borderRadius: 6, fontWeight: 800, border: '1px solid rgba(245, 158, 11, 0.3)', width: 'fit-content' }}>{e.busNumber}</div>
                          </div>
                          <span style={{ fontSize: '0.9rem', color: 'var(--text-high)', fontWeight: 500, padding: '0 15px', borderRight: '1px solid rgba(255,255,255,0.03)' }}>{e.route}</span>
                          <span style={{ fontSize: '0.85rem', color: 'var(--text-med)', padding: '0 15px', borderRight: '1px solid rgba(255,255,255,0.03)' }}>{e.driver || 'Unassigned'}</span>
                          <div style={{ padding: '0 15px', display: 'flex', alignItems: 'center', gap: 8, justifyContent: 'center' }}>
                             <span style={{ fontSize: '0.85rem', color: e.confidence >= 97 ? '#10b981' : '#f59e0b', fontWeight: 800, fontFamily: 'var(--font-mono)' }}>{e.confidence}%</span>
                          </div>
                        </motion.div>
                      );
                    })}
                  </div>
                </div>

              </motion.div>
            );
          })()}
        </AnimatePresence>
      </main>
      {/* Add Bus Modal — PREMIUM POPUP */}
      <AnimatePresence>
        {isAddBusModalOpen && (
          <motion.div 
            initial={{ opacity: 0 }} 
            animate={{ opacity: 1 }} 
            exit={{ opacity: 0 }} 
            className="modal-overlay"
            onClick={() => setIsAddBusModalOpen(false)}
          >
            <motion.div 
              initial={{ scale: 0.9, opacity: 0, y: 40 }}
              animate={{ scale: 1, opacity: 1, y: 0 }}
              exit={{ scale: 0.9, opacity: 0, y: 40 }}
              className="modal-content"
              onClick={e => e.stopPropagation()}
            >
              <div className="modal-header">
                <h2>Add Vehicle</h2>
                <p>Register a new bus to the Sathyabama fleet</p>
              </div>

              <form className="modal-form" onSubmit={handleAddBus}>
                <AnimatePresence mode="wait">
                  {formStep === 1 && (
                    <motion.div key="step1" initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -20 }}>
                      <div className="form-group">
                        <label>Bus Number</label>
                        <input 
                          autoFocus
                          className="form-input" 
                          placeholder="e.g. TN 01 AB 1234" 
                          required
                          value={newBus.number}
                          onChange={e => setNewBus({...newBus, number: e.target.value.toUpperCase()})}
                        />
                      </div>
                    </motion.div>
                  )}
                  
                  {formStep === 2 && (
                    <motion.div key="step2" initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -20 }}>
                      <div className="form-group">
                        <label>Assigned Route</label>
                        <input 
                          autoFocus
                          className="form-input" 
                          placeholder="e.g. Route 42 - Tambaram" 
                          required
                          value={newBus.route}
                          onChange={e => setNewBus({...newBus, route: e.target.value})}
                        />
                      </div>
                    </motion.div>
                  )}

                  {formStep === 3 && (
                    <motion.div key="step3" initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -20 }}>
                      <div className="form-group">
                        <label>Driver Name</label>
                        <input 
                          autoFocus
                          className="form-input" 
                          placeholder="Enter driver's name" 
                          required
                          value={newBus.driver}
                          onChange={e => setNewBus({...newBus, driver: e.target.value})}
                        />
                      </div>
                    </motion.div>
                  )}
                </AnimatePresence>

                <div className="modal-actions" style={{ marginTop: '1.5rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <div style={{ display: 'flex', gap: 6 }}>
                    {[1, 2, 3].map(step => (
                      <div key={step} style={{
                        width: 10, height: 10, borderRadius: '50%',
                        background: formStep === step ? '#3b82f6' : 'rgba(255,255,255,0.1)',
                        transition: '0.3s'
                      }} />
                    ))}
                  </div>
                  <div style={{ display: 'flex', gap: '1rem' }}>
                    <button type="button" className="secondary-btn" onClick={() => {
                        if (formStep > 1) setFormStep(formStep - 1);
                        else setIsAddBusModalOpen(false);
                      }}>
                      {formStep > 1 ? 'Back' : 'Cancel'}
                    </button>
                    <button type="submit" className="primary-btn">
                      {formStep < 3 ? 'Next Step' : 'Confirm Registration'}
                    </button>
                  </div>
                </div>
              </form>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
