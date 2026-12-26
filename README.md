# MagicMirror

MagicMirror is a browser-based dashboard with a Python/Flask API backend and a
Node.js/Express frontend. The current dashboard displays a local clock, weather,
New York Times headlines, and Google Calendar events.

## Requirements

- Python 3.11 or newer
- Node.js 18 or newer (the Express API proxy uses Node's built-in `fetch`)
- npm
- A New York Times Top Stories API key
- Optional: Google Calendar OAuth desktop-app credentials

## Project layout

```text
MagicMirror/
├── backend/
│   ├── main.py
│   ├── calendar_module.py
│   ├── quickstart.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── app.js
│   ├── home.html
│   ├── package.json
│   ├── package-lock.json
│   └── js/
├── magic-mirror-start.sh
└── README.md
```

## Local development setup

### 1. Configure the backend

From the project root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cp backend/.env.example backend/.env
```

Edit `backend/.env` and set `NYT_API`. The weather defaults to Raleigh, North
Carolina; set `WEATHER_LATITUDE` and `WEATHER_LONGITUDE` to change the location.
Set `WEATHER_USER_AGENT` to an identifiable application name and contact email
for requests to weather.gov.

### 2. Configure Google Calendar (optional)

Download an OAuth **Desktop app** client JSON file from Google Cloud Console and
save it as `backend/credentials.json`. Do not commit this file.

Authorize once from a machine with a browser:

```bash
source .venv/bin/activate
python backend/quickstart.py
```

A browser window opens for Google authorization. The script saves the resulting
refreshable token to `backend/tokens/token.json`. The running Flask server does
not launch an interactive login flow. Keep the token file private and back it up
securely. If you deploy with Docker later, this token directory must be persisted
outside the container.

If you do not configure Google Calendar, the dashboard's calendar panel will
retry and log the unavailable service; the rest of the dashboard can still run.

### 3. Install the frontend

Install dependencies:

```bash
cd frontend
npm ci
```

## Start

### 1. Start the backend (Terminal 1)

In a separate terminal from the project root:

```bash
source .venv/bin/activate
python backend/main.py
```

### 2. Start the frontend (Terminal 2)

In another terminal:

```bash
cd frontend
npm start
```

Open <http://localhost:3000>. The frontend makes same-origin requests to
`/api/...`; Express forwards them to Flask at `http://127.0.0.1:5000` by default.
This avoids hardcoding the backend address in browser JavaScript and allows the
backend target to be changed with the `BACKEND_URL` environment variable.

For example, if Flask runs elsewhere:

```bash
BACKEND_URL=http://192.168.1.50:5000 npm start
```

The Flask API listens on `0.0.0.0:5000` and exposes `/health` for a basic health
check. Do not expose the Flask port directly to the public internet.

## Refresh and recovery behavior

- Clock updates locally every second.
- Weather refreshes every 30 minutes.
- News refreshes every 15 minutes.
- Calendar refreshes every 5 minutes.
- Failed data requests retry with a backoff, starting at 5 seconds and capped at
  60 seconds. This helps the display recover if the backend or network starts late.
- Upstream HTTP requests have finite timeouts so a slow external API cannot hang
  a request indefinitely.

## Local Raspberry Pi launcher

`magic-mirror-start.sh` is a convenience launcher for a non-Docker local setup.
It expects a `.venv`, Node dependencies, Chromium, and `curl` to be installed.
It starts both servers, waits for the frontend, then opens Chromium in kiosk mode.

This script is not yet the production boot configuration. The Raspberry Pi
Docker Compose setup and systemd-managed kiosk startup will be added after the
application is tested on the target Pi.

## Security notes

Never commit `.env`, `credentials.json`, or `tokens/token.json`. The repository's
`.gitignore` excludes these files. Use `backend/.env.example` as a template, not
as a place to store real secrets.
