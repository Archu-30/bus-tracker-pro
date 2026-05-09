import express from 'express';
import http from 'http';
import { Server } from 'socket.io';
import cors from 'cors';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import jwt from 'jsonwebtoken';
import bcrypt from 'bcryptjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const app = express();
const server = http.createServer(app);
const io = new Server(server, {
  cors: {
    origin: "*",
    methods: ["GET", "POST"]
  }
});

const JWT_SECRET = 'sathyabama_secret_key_2026';
const DATA_FILE = path.join(__dirname, 'data.json');

app.use(cors());
app.use(express.json());

// Serve static frontend files
app.use(express.static(__dirname));

// Initial storage structure
const INITIAL_DATA = {
  users: [
    { 
      id: 1, 
      username: 'admin', 
      password: bcrypt.hashSync('admin123', 10), 
      role: 'admin',
      name: 'System Administrator'
    }
  ],
  entries: [],
  busFleet: [
    { number: "TN01AB1234", route: "Route 1 - Tambaram", driver: "Rajan M", capacity: 52, status: "arrived" },
    { number: "TN02CD5678", route: "Route 2 - Chromepet", driver: "Murugan K", capacity: 52, status: "arrived" },
    { number: "TN03EF9012", route: "Route 3 - Velachery", driver: "Selvam R", capacity: 52, status: "pending" },
    { number: "TN04GH3456", route: "Route 4 - Pallavaram", driver: "Kumar S", capacity: 52, status: "pending" },
    { number: "TN05IJ7890", route: "Route 5 - Guduvanchery", driver: "Anand V", capacity: 52, status: "arrived" },
    { number: "TN06KL2345", route: "Route 6 - Vandalur", driver: "Priya N", capacity: 52, status: "late" },
    { number: "TN07MN6789", route: "Route 7 - Urapakkam", driver: "Babu T", capacity: 52, status: "pending" },
    { number: "TN08OP1234", route: "Route 8 - Perungalathur", driver: "Senthil D", capacity: 52, status: "arrived" },
  ]
};

let db = INITIAL_DATA;

// Load DB
if (fs.existsSync(DATA_FILE)) {
  try {
    db = JSON.parse(fs.readFileSync(DATA_FILE));
  } catch (e) {
    console.error("DB Load Error, using defaults");
  }
}

const saveDB = () => fs.writeFileSync(DATA_FILE, JSON.stringify(db, null, 2));

// Auth Routes
app.post('/api/login', (req, res) => {
  const { username, password } = req.body;
  const user = db.users.find(u => u.username === username);
  
  if (user && bcrypt.compareSync(password, user.password)) {
    const token = jwt.sign({ id: user.id, username: user.username, role: user.role }, JWT_SECRET, { expiresIn: '1d' });
    res.json({ token, user: { name: user.name, role: user.role } });
  } else {
    res.status(401).json({ message: 'Invalid credentials' });
  }
});

// Real-time Events
io.on('connection', (socket) => {
  socket.emit('init', { entries: db.entries, busFleet: db.busFleet });

  socket.on('addEntry', (entry) => {
     const newEntry = { id: `E${Date.now()}`, ...entry, timestamp: Date.now() };
     db.entries.unshift(newEntry);
     db.busFleet = db.busFleet.map(b => 
       b.number === entry.busNumber ? { ...b, status: 'arrived', entryTime: entry.entryTime, passengers: entry.passengers } : b
     );
     saveDB();
     io.emit('dbUpdate', { entries: db.entries, busFleet: db.busFleet });
  });

  socket.on('updateFleet', (fleet) => {
    db.busFleet = fleet;
    saveDB();
    io.emit('dbUpdate', { entries: db.entries, busFleet: db.busFleet });
  });
});

// Static serving
app.use(express.static(__dirname));

// Explicit fallback to ensure index.html always loads
app.get('*', (req, res) => {
  res.sendFile(path.join(__dirname, 'index.html'));
});

const PORT = process.env.PORT || 3000;
server.listen(PORT, () => console.log(`Server v2 running on port ${PORT}`));
