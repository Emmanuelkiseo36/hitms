# How to Run HITMS

This guide explains how to run HITMS on a developer machine and how to verify everything works before hospital deployment.

> **Want a free public URL for testing?** See **[Free Hosting (Render.com)](FREE_HOSTING.md)**.

---

## What You Need

| Component | Development | Production (Hospital) |
|-----------|-------------|----------------------|
| Python | 3.12+ | 3.12+ (in Docker) |
| Node.js | 20+ | Not required on server (built into image) |
| PostgreSQL | Optional (SQLite for dev) | Required |
| Redis | Optional (in-memory channels for dev) | Required |
| Docker | Optional | Recommended |

---

## Option A — Quick Local Run (Windows, No Docker)

Best for development and testing on a single PC.

### 1. Start the backend

Open **PowerShell**:

```powershell
cd D:\final v2\hitms\backend

# First time only
python -m venv venv
.\venv\Scripts\pip install -r requirements.txt

# Every run
$env:USE_SQLITE="true"
$env:USE_INMEMORY_CHANNELS="true"
$env:DJANGO_SETTINGS_MODULE="hitms.settings.development"
.\venv\Scripts\python manage.py migrate
.\venv\Scripts\python manage.py seed_data
.\venv\Scripts\python manage.py runserver 127.0.0.1:8001
```

Backend API: **http://127.0.0.1:8001/api/v1/**  
API docs: **http://127.0.0.1:8001/api/docs/**

### 2. Start the frontend

Open a **second PowerShell** window:

```powershell
cd D:\final v2\hitms\frontend

# First time only
npm install

# Every run
$env:VITE_API_BASE_URL="http://127.0.0.1:8001/api/v1"
npm run dev
```

Web UI: **http://localhost:5173**

### 3. Log in

| Username | Password | Role |
|------------|----------|------|
| `itadmin` | `ChangeMe123!` | IT Administrator |
| `superadmin` | `ChangeMe123!` | Super Administrator |
| `technician` | `ChangeMe123!` | IT Technician |

> Seed users require a password change on first login.

### 4. Optional — generate demo data

```powershell
cd D:\final v2\hitms\backend
$env:USE_SQLITE="true"
$env:USE_INMEMORY_CHANNELS="true"
.\venv\Scripts\python manage.py generate_demo_data
.\venv\Scripts\python manage.py run_analytics_cycle
```

Enable **Demo Mode** in Settings → Features to see the demo data button on Analytics.

---

## Option B — Docker Compose (Development)

```powershell
cd D:\final v2\hitms
copy .env.example .env
docker compose up -d --build
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000/api/v1/ |
| API docs | http://localhost:8000/api/docs/ |

First startup runs migrations and seed data automatically.

Stop:

```powershell
docker compose down
```

---

## Option C — Run Tests

```powershell
cd D:\final v2\hitms\backend
$env:USE_SQLITE="true"
$env:USE_INMEMORY_CHANNELS="true"
$env:DJANGO_SETTINGS_MODULE="hitms.settings.development"
.\venv\Scripts\python manage.py test tests -v 1
```

Expected: **43 tests passing**.

---

## Monitoring Agent (Windows PCs)

Install the agent on hospital workstations you want to monitor.

```powershell
cd D:\final v2\hitms\agent
python -m venv venv
.\venv\Scripts\pip install -r requirements.txt
```

1. In HITMS web UI: **Agents → Generate Enrollment Token**
2. Enroll the agent:

```powershell
$env:HITMS_SERVER_URL="http://127.0.0.1:8001/api/v1"
.\venv\Scripts\python main.py enroll --token YOUR_TOKEN_HERE
```

3. In HITMS: **Agents → Pending** → Approve the agent
4. Run the agent:

```powershell
.\venv\Scripts\python main.py run --interval 60
```

For hospital deployment, set `HITMS_SERVER_URL` to your hospital server URL (see [Hospital Network Deployment](HOSPITAL_NETWORK_DEPLOYMENT.md)).

---

## Background Tasks (Optional for Local Dev)

Requires Redis running locally:

```powershell
# Terminal 1 — worker
cd hitms\backend
celery -A hitms worker -l info

# Terminal 2 — scheduler
celery -A hitms beat -l info
```

These run automatically in Docker Compose and production.

---

## Useful Management Commands

Run from `hitms/backend` with venv activated:

| Command | Purpose |
|---------|---------|
| `python manage.py seed_data` | Create roles, demo users, sample data |
| `python manage.py run_monitoring_cycle` | Check for offline devices |
| `python manage.py run_analytics_cycle` | Run aggregation + anomaly detection |
| `python manage.py generate_demo_data` | Create simulated metrics |
| `python manage.py poll_snmp_devices` | Poll SNMP-enabled devices |
| `python manage.py cleanup_old_metrics --days 30` | Delete old raw metrics |

---

## Health Check

```powershell
curl http://127.0.0.1:8001/api/v1/health/
```

Response when healthy:

```json
{
  "status": "healthy",
  "backend": "ok",
  "database": "ok",
  "redis": "ok",
  "version": "1.0.0"
}
```

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Port 8000 in use | Use port 8001: `runserver 127.0.0.1:8001` |
| Frontend can't reach API | Set `VITE_API_BASE_URL` to match backend port |
| Login fails after seed | Run `seed_data` again; use credentials above |
| CORS errors | Add frontend origin to `CORS_ALLOWED_ORIGINS` in `.env` |
| Redis shows error in health | Normal in SQLite dev mode; use Docker or install Redis |

---

## Next Step

For deploying to the hospital LAN so all staff devices can access HITMS, see **[Hospital Network Deployment Guide](HOSPITAL_NETWORK_DEPLOYMENT.md)**.
