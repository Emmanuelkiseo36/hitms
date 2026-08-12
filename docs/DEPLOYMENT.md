# HITMS Deployment Guide

> **Deploying to the hospital LAN?** See the complete guide: **[Hospital Network Deployment](HOSPITAL_NETWORK_DEPLOYMENT.md)**  
> **Running locally for development?** See: **[How to Run](HOW_TO_RUN.md)**

## Development (Docker)

```bash
cd hitms
cp .env.example .env
docker compose up -d --build
```

Services:
- Frontend: http://localhost:5173
- Backend: http://localhost:8000
- PostgreSQL: localhost:5432
- Redis: localhost:6379
- Celery worker + beat (scheduled monitoring, analytics, SNMP)

## Development (Local — Windows)

```powershell
cd hitms\backend
python -m venv venv
.\venv\Scripts\pip install -r requirements.txt
$env:USE_SQLITE="true"
$env:USE_INMEMORY_CHANNELS="true"
.\venv\Scripts\python manage.py migrate
.\venv\Scripts\python manage.py seed_data
.\venv\Scripts\python manage.py runserver 127.0.0.1:8001

cd hitms\frontend
npm install
$env:VITE_API_BASE_URL="http://localhost:8001/api/v1"
npm run dev
```

Optional background tasks (requires Redis):

```powershell
celery -A hitms worker -l info
celery -A hitms beat -l info
```

## Production (Hospital LAN — Docker)

```bash
cp .env.production.example .env
# Edit .env with hospital hostname, IP, and passwords
docker compose -f docker-compose.prod.yml up -d --build
docker compose -f docker-compose.prod.yml exec backend python manage.py createsuperuser
```

Full guide: **[Hospital Network Deployment](HOSPITAL_NETWORK_DEPLOYMENT.md)**

## Production Checklist

1. Set `DJANGO_SETTINGS_MODULE=hitms.settings.production`
2. Set strong `DJANGO_SECRET_KEY` and `SNMP_ENCRYPTION_KEY`
3. Set `DJANGO_DEBUG=False` and `DEMO_MODE_ENABLED=False`
4. Configure `DJANGO_ALLOWED_HOSTS` and CORS/CSRF origins
5. Deploy PostgreSQL 16 and Redis on dedicated VMs
6. Run migrations and create superuser (do not use seed passwords)
7. Run `collectstatic` and serve frontend via nginx
8. Deploy gunicorn + celery worker + celery beat
9. Configure TLS at nginx (`docker/nginx/hitms.conf`)
10. Restrict firewall to hospital LAN
11. Schedule database backups (`scripts/backup_db.sh`)

## Scheduled Tasks (Celery Beat)

| Task | Interval | Purpose |
|------|----------|---------|
| `monitoring.check_offline_devices` | 60s | Agent offline detection |
| `analytics.run_cycle` | 1 hour | Aggregation, anomalies, predictions |
| `monitoring.poll_snmp_devices` | 5 min | SNMP device polling |

## Management Commands

```bash
python manage.py run_monitoring_cycle      # Offline detection (manual)
python manage.py run_analytics_cycle       # Analytics pipeline (manual)
python manage.py generate_demo_data        # Demo metrics (dev only)
python manage.py poll_snmp_devices         # SNMP poll (manual)
python manage.py cleanup_old_metrics       # Retention cleanup
```

## Health & Monitoring

- Public health: `GET /api/v1/health/` (database + redis)
- Admin status: `GET /api/v1/system/status/` (requires `settings.manage`)

## HTTPS (nginx)

Use `docker/nginx/hitms.conf` as a starting point. Terminate TLS at nginx and proxy `/api/` to gunicorn.

## Database Backup

```bash
./scripts/backup_db.sh
# Windows: .\scripts\backup_db.ps1
```

Restore:

```bash
psql -U hitms hitms < backups/hitms_backup_20260812.sql
```

## First Login Security

Seed users are created with `must_change_password=True`. Users are redirected to `/change-password` on first login.
