# HITMS — Hospital IT Monitoring and Management System

**Centralized IT Infrastructure Monitoring, Asset Management, Maintenance and Intelligent Alerting Platform**

HITMS monitors hospital **IT infrastructure only** — not patient medical information. It is designed to run entirely on the hospital local network with no internet dependency.

---

## Documentation (Start Here)

| Document | Description |
|----------|-------------|
| **[How to Run](docs/HOW_TO_RUN.md)** | Run locally for development and testing |
| **[Hospital Network Deployment](docs/HOSPITAL_NETWORK_DEPLOYMENT.md)** | Deploy on hospital LAN for all staff devices |
| **[Proposal Presentation](docs/HITMS_Proposal_Presentation.pptx)** | PowerPoint deck for stakeholder presentations |
| [Architecture](docs/ARCHITECTURE.md) | System design and modules |
| [API Reference](docs/API.md) | REST API endpoints |
| [Security](docs/SECURITY.md) | Security model and checklist |
| [Monitoring Agent](docs/MONITORING_AGENT.md) | Windows agent installation |

---

## Quick Start (Development)

### Windows — one command

```powershell
cd hitms
.\scripts\start_dev.ps1
```

Then open **http://localhost:5173** and log in with `itadmin` / `ChangeMe123!`

### Manual start

```powershell
# Backend (terminal 1)
cd hitms\backend
$env:USE_SQLITE="true"; $env:USE_INMEMORY_CHANNELS="true"
.\venv\Scripts\python manage.py migrate
.\venv\Scripts\python manage.py seed_data
.\venv\Scripts\python manage.py runserver 127.0.0.1:8001

# Frontend (terminal 2)
cd hitms\frontend
$env:VITE_API_BASE_URL="http://127.0.0.1:8001/api/v1"
npm run dev
```

Full details: **[docs/HOW_TO_RUN.md](docs/HOW_TO_RUN.md)**

---

## Hospital Production Deployment

Deploy to a hospital server so **any device on the hospital network** can access HITMS:

```
Staff browsers  →  http://hitms.hospital.local
Monitoring agents  →  http://hitms.hospital.local/api/v1
```

```bash
cd hitms
cp .env.production.example .env
# Edit .env with hospital IP, hostname, passwords
docker compose -f docker-compose.prod.yml up -d --build
```

Full step-by-step guide: **[docs/HOSPITAL_NETWORK_DEPLOYMENT.md](docs/HOSPITAL_NETWORK_DEPLOYMENT.md)**

---

## Demo Credentials (Development Only)

| Role | Username | Password |
|------|----------|----------|
| IT Administrator | `itadmin` | `ChangeMe123!` |
| Super Administrator | `superadmin` | `ChangeMe123!` |
| IT Technician | `technician` | `ChangeMe123!` |
| Department Officer | `deptofficer` | `ChangeMe123!` |
| Auditor | `auditor` | `ChangeMe123!` |

> Change all passwords before production. First login forces password change.

---

## Project Structure

```
hitms/
├── backend/              Django REST API + Celery tasks
├── frontend/             React + TypeScript web UI
├── agent/                Windows monitoring agent
├── docs/                 Documentation
├── docker/               nginx configs
├── scripts/              Dev startup, backup scripts
├── docker-compose.yml    Development stack
└── docker-compose.prod.yml  Production hospital stack
```

---

## Features

- **Authentication & RBAC** — 5 roles, 24 permissions
- **Device/asset management** — Registration, QR codes, departments, locations
- **Monitoring agents** — Heartbeat, CPU/RAM/disk metrics, offline detection
- **Alerts** — Threshold rules, acknowledge/resolve workflow
- **Maintenance** — Ticketing, schedules, notifications
- **Network discovery** — ICMP scan, approve/register flow
- **Reports** — CSV, Excel, PDF exports
- **Analytics** — Anomaly detection, predictive maintenance
- **SNMP monitoring** — Encrypted credentials, polling
- **Customization** — Theme, feature flags, dashboard widgets

---

## Tests

```powershell
cd hitms\backend
$env:USE_SQLITE="true"; $env:USE_INMEMORY_CHANNELS="true"
.\venv\Scripts\python manage.py test tests -v 1
```

**43 tests** — all phases covered.

---

## License

Proprietary — Hospital IT use only.
