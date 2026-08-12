# Hospital Network Deployment Guide

Deploy HITMS on the hospital **local area network (LAN)** so any authorized device connected to the hospital network can access the system via a browser — without requiring internet access.

---

## Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    HOSPITAL LAN (e.g. 192.168.10.0/24)          │
│                                                                 │
│  Staff PCs / Tablets ──► http://hitms.hospital.local            │
│  Monitoring Agents   ──► http://hitms.hospital.local/api/v1     │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  HITMS Server (VM or physical)  192.168.10.50            │   │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────┐ │   │
│  │  │ nginx    │  │ Django   │  │PostgreSQL│  │ Redis   │ │   │
│  │  │ :80/:443 │─►│ :8000    │  │ :5432    │  │ :6379   │ │   │
│  │  │ frontend │  │ gunicorn │  │ (internal│  │(internal│ │   │
│  │  └──────────┘  └──────────┘  └──────────┘  └─────────┘ │   │
│  │       Celery worker + Celery beat (background tasks)     │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

**Recommended server specs (100–500 devices):**

| Resource | Minimum | Recommended |
|----------|---------|-------------|
| CPU | 4 cores | 8 cores |
| RAM | 8 GB | 16 GB |
| Disk | 100 GB SSD | 250 GB SSD |
| OS | Ubuntu 22.04 LTS or Windows Server 2022 | Ubuntu 22.04 LTS |

---

## Step 1 — Plan Network Addressing

Choose a **static IP** for the HITMS server that will not change:

| Setting | Example |
|---------|---------|
| Server IP | `192.168.10.50` |
| Hostname | `hitms.hospital.local` |
| Subnet | `192.168.10.0/24` |
| Gateway | `192.168.10.1` |
| DNS | Hospital internal DNS server |

### DNS Record (Required)

Add an **A record** on the hospital DNS server:

```
hitms.hospital.local  →  192.168.10.50
```

Staff will open: **http://hitms.hospital.local**

If DNS is not available yet, users can use **http://192.168.10.50** directly.

---

## Step 2 — Prepare the Server

### Option A: Ubuntu Server with Docker (Recommended)

```bash
# Install Docker
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER

# Install Docker Compose plugin
sudo apt install docker-compose-plugin -y

# Clone or copy HITMS to the server
sudo mkdir -p /opt/hitms
sudo chown $USER:$USER /opt/hitms
# Copy project files to /opt/hitms
```

### Option B: Windows Server

1. Install [Docker Desktop](https://www.docker.com/products/docker-desktop/) or Docker Engine
2. Copy the `hitms` folder to `C:\HITMS`
3. Use PowerShell for all commands below (replace paths accordingly)

---

## Step 3 — Configure Environment

```bash
cd /opt/hitms
cp .env.production.example .env
nano .env   # or notepad .env on Windows
```

**Critical values to change:**

```env
HITMS_HOSTNAME=hitms.hospital.local
HITMS_HTTP_PORT=80

DJANGO_SECRET_KEY=<generate-a-50+-character-random-string>
POSTGRES_PASSWORD=<strong-database-password>
SNMP_ENCRYPTION_KEY=<generate-fernet-key>

DJANGO_ALLOWED_HOSTS=hitms.hospital.local,192.168.10.50,backend
CORS_ALLOWED_ORIGINS=http://hitms.hospital.local,http://192.168.10.50
CSRF_TRUSTED_ORIGINS=http://hitms.hospital.local,http://192.168.10.50

USE_HTTPS=false
DEMO_MODE_ENABLED=False
```

Update `DATABASE_URL` with the same password as `POSTGRES_PASSWORD`.

### Generate secret keys

```bash
# Django secret key
python3 -c "import secrets; print(secrets.token_urlsafe(64))"

# Fernet key for SNMP encryption
python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

---

## Step 4 — Deploy with Docker Compose (Production)

```bash
cd /opt/hitms
docker compose -f docker-compose.prod.yml up -d --build
```

Verify containers are running:

```bash
docker compose -f docker-compose.prod.yml ps
```

Expected services: `postgres`, `redis`, `backend`, `frontend`, `celery`, `celery-beat`

### Create admin user (first deployment)

Do **not** rely on seed passwords in production. Create a real admin:

```bash
docker compose -f docker-compose.prod.yml exec backend python manage.py createsuperuser
```

Or seed once for initial setup, then change all passwords immediately:

```bash
docker compose -f docker-compose.prod.yml exec backend python manage.py seed_data
```

---

## Step 5 — Configure Hospital Firewall

Allow **only hospital LAN** access to HITMS. Block access from the internet.

| Rule | Direction | Port | Source | Action |
|------|-----------|------|--------|--------|
| HITMS Web | Inbound | 80 | Hospital LAN subnet | Allow |
| HITMS HTTPS | Inbound | 443 | Hospital LAN subnet | Allow (when TLS enabled) |
| HITMS Web | Inbound | 80 | Internet | **Deny** |
| PostgreSQL | Inbound | 5432 | Any external | **Deny** (internal Docker only) |
| Redis | Inbound | 6379 | Any external | **Deny** (internal Docker only) |

**Windows Firewall example (PowerShell as Admin):**

```powershell
New-NetFirewallRule -DisplayName "HITMS HTTP LAN" `
  -Direction Inbound -Protocol TCP -LocalPort 80 `
  -RemoteAddress 192.168.10.0/24 -Action Allow
```

---

## Step 6 — Verify Access from Hospital Devices

From any PC on the hospital network:

1. Open a browser
2. Navigate to **http://hitms.hospital.local** (or `http://192.168.10.50`)
3. Log in with admin credentials
4. Confirm dashboard loads and devices page works

### Health check (from any LAN PC)

```
http://hitms.hospital.local/api/v1/health/
```

Should return `"status": "healthy"` or `"degraded"` (degraded if Redis unreachable — fix before go-live).

---

## Step 7 — Deploy Monitoring Agents on Hospital PCs

On each Windows PC/server to monitor:

```powershell
cd C:\HITMS\agent
python -m venv venv
.\venv\Scripts\pip install -r requirements.txt
```

1. In HITMS web UI: **Agents → Generate Enrollment Token**
2. On the target PC:

```powershell
$env:HITMS_SERVER_URL="http://hitms.hospital.local/api/v1"
.\venv\Scripts\python main.py enroll --token PASTE_TOKEN_HERE
```

3. Approve the agent in HITMS web UI
4. Install as a Windows scheduled task or service:

```powershell
# Run every minute at startup (example)
.\venv\Scripts\python main.py run --interval 60
```

For production, deploy the agent via Group Policy or your IT software distribution tool.

---

## Step 8 — Enable HTTPS (Recommended)

Once the hospital has an internal CA or SSL certificate:

1. Place certificate files on the server:
   - `/etc/ssl/hitms/hitms.crt`
   - `/etc/ssl/hitms/hitms.key`

2. Use `docker/nginx/hitms.conf` (TLS version) instead of `default.conf`

3. Update `.env`:

```env
USE_HTTPS=true
HITMS_HTTP_PORT=443
CORS_ALLOWED_ORIGINS=https://hitms.hospital.local
CSRF_TRUSTED_ORIGINS=https://hitms.hospital.local
```

4. Update agent URL:

```powershell
$env:HITMS_SERVER_URL="https://hitms.hospital.local/api/v1"
```

---

## Step 9 — Backups and Maintenance

### Daily database backup (cron on Linux)

```bash
# Add to crontab: crontab -e
0 2 * * * cd /opt/hitms && POSTGRES_PASSWORD=yourpassword ./scripts/backup_db.sh
```

Windows: schedule `scripts\backup_db.ps1` in Task Scheduler.

### Update HITMS

```bash
cd /opt/hitms
git pull   # or copy new files
docker compose -f docker-compose.prod.yml up -d --build
docker compose -f docker-compose.prod.yml exec backend python manage.py migrate
```

### View logs

```bash
docker compose -f docker-compose.prod.yml logs -f backend
docker compose -f docker-compose.prod.yml logs -f celery
```

---

## Alternative: Manual Deployment (No Docker)

For hospitals that cannot use Docker:

### Backend (Windows Server)

```powershell
cd C:\HITMS\backend
python -m venv venv
.\venv\Scripts\pip install -r requirements.txt

# Install PostgreSQL 16 and Redis separately, then configure .env
$env:DJANGO_SETTINGS_MODULE="hitms.settings.production"
.\venv\Scripts\python manage.py migrate
.\venv\Scripts\python manage.py collectstatic --noinput
.\venv\Scripts\gunicorn hitms.wsgi:application --bind 0.0.0.0:8000 --workers 3
```

Run Celery worker and beat as Windows Services.

### Frontend

```powershell
cd C:\HITMS\frontend
npm install
npm run build
# Serve dist/ folder via IIS or nginx
```

Configure IIS or nginx to:
- Serve `frontend/dist/` at `/`
- Proxy `/api/` to `http://127.0.0.1:8000`

---

## Network Requirements Summary

| From | To | Port | Protocol | Purpose |
|------|----|------|----------|---------|
| Hospital LAN PCs | HITMS Server | 80/443 | HTTP(S) | Web UI |
| Hospital LAN PCs | HITMS Server | 80/443 | HTTP(S) | API |
| Monitored PCs | HITMS Server | 80/443 | HTTP(S) | Agent heartbeat/metrics |
| HITMS Server | Hospital LAN devices | 161 | SNMP | Network device polling (optional) |
| HITMS Server | Hospital LAN devices | ICMP | Ping | Network discovery (optional) |

**No internet connection required** for core HITMS operation.

---

## Post-Deployment Checklist

- [ ] Server has static IP on hospital LAN
- [ ] DNS record `hitms.hospital.local` resolves correctly
- [ ] Firewall allows LAN access, blocks external access
- [ ] All default seed passwords changed
- [ ] `DEMO_MODE_ENABLED=False` in production
- [ ] Strong `DJANGO_SECRET_KEY` and `POSTGRES_PASSWORD` set
- [ ] Health endpoint returns healthy: `/api/v1/health/`
- [ ] Test login from at least 3 different LAN devices
- [ ] At least one monitoring agent enrolled and approved
- [ ] Database backup scheduled
- [ ] IT staff trained on HITMS admin functions

---

## Support Contacts

Document your hospital-specific details here:

| Item | Value |
|------|-------|
| HITMS Server IP | _______________ |
| HITMS URL | _______________ |
| IT Admin Contact | _______________ |
| Backup Location | _______________ |

---

## Related Documentation

- [How to Run](HOW_TO_RUN.md) — Development and local testing
- [Deployment Guide](DEPLOYMENT.md) — Technical deployment reference
- [Security](SECURITY.md) — Security checklist
- [Monitoring Agent](MONITORING_AGENT.md) — Agent installation
