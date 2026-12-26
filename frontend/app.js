const express = require('express');
const path = require('path');

const app = express();
const PORT = Number(process.env.PORT || 3000);
const BACKEND_URL = (process.env.BACKEND_URL || 'http://127.0.0.1:5000').replace(/\/$/, '');

app.use(express.static(path.join(__dirname)));

// Proxy browser API requests through Express. This keeps the browser on one
// origin and allows the backend URL to be a private Docker Compose service.
app.use('/api', async (req, res) => {
    if (req.method !== 'GET') {
        return res.sendStatus(405);
    }

    const targetUrl = `${BACKEND_URL}${req.originalUrl.slice('/api'.length)}`;
    try {
        const upstream = await fetch(targetUrl, {
            method: 'GET',
            headers: { accept: 'application/json' },
            signal: AbortSignal.timeout(15000),
        });
        const body = await upstream.text();
        res.status(upstream.status);
        res.type(upstream.headers.get('content-type') || 'application/json');
        return res.send(body);
    } catch (error) {
        console.error(`Backend request failed (${targetUrl}):`, error.message);
        return res.status(502).json({ error: 'Backend is temporarily unavailable' });
    }
});

app.get('/', (req, res) => {
    res.sendFile(path.join(__dirname, 'home.html'));
});

app.listen(PORT, '0.0.0.0', () => {
    console.log(`MagicMirror frontend listening on port ${PORT}`);
    console.log(`Backend target: ${BACKEND_URL}`);
});
