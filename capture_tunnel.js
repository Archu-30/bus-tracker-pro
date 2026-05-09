import { spawn } from 'child_process';
import fs from 'fs';

const logFile = 'tunnel_capture.log';
if (fs.existsSync(logFile)) fs.unlinkSync(logFile);

const child = spawn('npx', ['cloudflared', 'tunnel', '--url', 'http://localhost:5173'], { shell: true });

child.stdout.on('data', (data) => {
    fs.appendFileSync(logFile, data);
    console.log(data.toString());
});
z
child.stderr.on('data', (data) => {
    fs.appendFileSync(logFile, data);
    console.log(data.toString());
});

console.log("Tunnel started, waiting for URL...");
setTimeout(() => {
    console.log("Capture timeout reached.");
    // We don't exit the process here if we want the tunnel to stay alive, 
    // but for now we just want the URL.
}, 30000);
