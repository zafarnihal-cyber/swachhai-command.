
# SwachhAI Command — BBMP Bengaluru

A runnable municipal command-center demo with a FastAPI simulation backend and a React/Vite dashboard. It seeds 28 Bengaluru smart bins and five BBMP-style fleet vehicles, simulates IoT fill telemetry, sensor anomalies, dispatches, collections, and truck movement.

> **Important scope note:** This is a production-style demonstration scaffold, not a deployed municipal system. Telemetry, vehicle positions, anomaly events, route savings, and Street Vision results are simulated. The route panel presents a CVRP-inspired heuristic benchmark; it is not a live solver or a verified road-network route. Street Vision is a mock analyzer and does not run a trained computer-vision model. OpenStreetMap/CARTO tiles require internet access.

## Project structure

```text
swachhai-command/
├── backend/
│   ├── main.py
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── .env.example
│   └── src/
│       ├── main.jsx
│       ├── App.jsx
│       └── style.css
└── README.md
```

## Run locally

Requirements: Python 3.10+, Node.js 18+.

### 1. Start API

```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

API docs: http://localhost:8000/docs

### 2. Start frontend

Open another terminal:

```bash
cd frontend
npm install
```

Create `.env` from `.env.example` if needed:

```env
VITE_API_URL=http://localhost:8000
```

Then run:

```bash
npm run dev
```

Open http://localhost:5173.

## Demo controls

- Play / Pause: starts or stops the telemetry and fleet simulation.
- Speed: changes fill and truck movement rate (1×, 2×, 5×).
- Reset: restores seeded Bengaluru bin and fleet state.
- Dispatch: assigns an eligible high-fill bin to an available truck.
- Force overflow: sets a selected bin to 100% and creates a demo alert.
- Select map markers or table rows to open the inspector.
- Route selector toggles the AI-style route line, fixed-route visual, or hides routes.
- Upload a photo in AI Insights to run the clearly labelled mock triage.

## Deployment

### Backend — Render

1. Create a new **Web Service** from the repository.
2. Set root directory to `backend`.
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. The API is stateless only at process level: its in-memory simulation resets on restart and is not shared across multiple instances. Use one instance for the demo.

### Frontend — Vercel

1. Import the repository and set root directory to `frontend`.
2. Framework preset: Vite.
3. Build command: `npm run build`; output directory: `dist`.
4. Add environment variable `VITE_API_URL=https://YOUR-RENDER-SERVICE.onrender.com`.
5. Redeploy after setting the variable.

Configure backend CORS to your production frontend origin before public deployment. The sample currently allows all origins for local demo convenience.

## Production hardening checklist

Before real BBMP deployment, replace in-memory state with PostgreSQL/TimescaleDB, add authenticated RBAC, audit logs, TLS, rate limiting, secrets management, observability, data retention policies, and device identity/signature validation. Replace the simulator with authenticated MQTT/IoT ingestion; add a real anomaly model trained on sensor history; use a road-network graph and a tested CVRP solver (e.g. OR-Tools) with vehicle capacities, shift windows, traffic costs, and depot constraints; and deploy a real, validated vision model. Verify all locations and operational data with BBMP before operational use.
