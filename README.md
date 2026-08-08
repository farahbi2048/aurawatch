# AuraWatch

AuraWatch is a portfolio-stage environmental-intelligence prototype for Tasmania. It combines an immediate, clearly labelled demonstration with an optional live connection to EPA Tasmania's BLANkET monitoring data.

The project is deliberately split into two deployable applications:

- `backend/`: FastAPI, SQLite, EPA ingestion, health categorisation, anomaly persistence and nearest-station APIs.
- `frontend/`: React, TypeScript and Vite, with an instant bundled demo that does not wait for the backend to wake.

## Product boundaries

AuraWatch is monitoring support, not an emergency or regulatory service. It does not identify pollution sources, determine legal breaches, replace EPA investigation or provide medical advice. Live BLANkET readings are indicative and may not be quality controlled.

The public demo keeps three states explicit:

- **Demo:** bundled or generated simulated information.
- **Connecting/offline:** the public backend is sleeping or unavailable, while the demo remains usable.
- **Live:** current EPA observations have been retrieved.

## Architecture

```text
Vercel: React frontend
        |
        | HTTPS
        v
Render: FastAPI backend
        |
        +-- EPA particle and meteorological text feeds
        +-- SQLite in local development
        +-- Recreated SQLite demo database on ephemeral hosting
```

The backend's data-source preference is deliberate: when a station has live observations, API summaries use live readings; otherwise they use clearly marked demo readings.

## Run locally

Requirements:

- Python 3.12+
- Node.js 20+
- pnpm or npm

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Open:

- API: `http://localhost:8000`
- Interactive documentation: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

The default local database is `backend/data/aurawatch.db`. Runtime database files are ignored by Git.

### Frontend

In another terminal:

```powershell
cd frontend
pnpm install
pnpm dev
```

Open `http://localhost:5173`.

## API highlights

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Deployment health check |
| `GET` | `/api/v1/meta` | Mode and responsible-use metadata |
| `GET` | `/api/v1/stations` | Every station with its latest summary |
| `GET` | `/api/v1/stations/nearest` | Nearest station to a coordinate |
| `GET` | `/api/v1/stations/{code}/readings` | Station time series |
| `POST` | `/api/v1/ingest/live` | Fetch and store the latest EPA snapshot |
| `POST` | `/api/v1/demo/anomaly/{code}` | Inject a labelled, three-reading demonstration event |
| `POST` | `/api/v1/demo/reset` | Recreate deterministic demonstration data |

Health categories require six ten-minute samples before AuraWatch presents a rolling-hour value. The anomaly score uses a robust median/MAD baseline for the portfolio demonstration. This is intentionally not described as a validated machine-learning model.

## Test and build

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -q

cd ..\frontend
pnpm build
```

## Deploy the backend to Render

1. Push this repository to GitHub.
2. In Render, create a Blueprint from the repository's `render.yaml`.
3. Set `ALLOWED_ORIGINS` to the final Vercel URL, for example `https://aurawatch.vercel.app`.
4. Deploy and record the generated `https://...onrender.com` URL.

The free Render filesystem is ephemeral. The hosted backend therefore uses `/tmp/aurawatch.db` and recreates the demonstration database whenever necessary. This is suitable for a portfolio demonstration, not continuous historical retention.

## Deploy the frontend to Vercel

1. Import the GitHub repository into Vercel.
2. Set the project root directory to `frontend`.
3. Use the detected Vite build settings.
4. Add `VITE_API_URL=https://your-render-service.onrender.com`.
5. Deploy, then add the resulting Vercel origin to Render's `ALLOWED_ORIGINS`.

The frontend displays its bundled demo immediately while attempting to connect to the Render API in the background.

## Data attribution

Live particle and meteorological observations are sourced from the Environment Protection Authority Tasmania BLANkET network and used under the Creative Commons Attribution-ShareAlike 4.0 International licence.

- Particle feed: <https://epa.tas.gov.au/air/live/epa_tas_latest_particle_data.txt>
- Meteorological feed: <https://epa.tas.gov.au/air/live/epa_tas_latest_met.txt>
- Licence: <https://creativecommons.org/licenses/by-sa/4.0/>

EPA Tasmania does not endorse AuraWatch or its use of the data. AuraWatch transforms the source feeds by parsing, merging, storing, summarising and visualising observations.

## Planned next increments

1. Accumulate genuine station history in persistent PostgreSQL.
2. Evaluate station-specific seasonal baselines against known events.
3. Add weather-aware anomaly features and formal validation metrics.
4. Conduct community-user discovery and accessibility testing.
5. Add verified notification subscriptions only after alert precision is evaluated.

