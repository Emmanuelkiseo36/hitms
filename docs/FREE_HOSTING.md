# Free hosting deployment for HITMS (testing)

Deploy HITMS to **Render.com free tier** — one URL serves both the web UI and API.

## What you get

| Item | Details |
|------|---------|
| Cost | **$0** on Render free plan |
| URL | `https://your-app-name.onrender.com` |
| Login | `itadmin` / `ChangeMe123!` (after seed) |
| Database | SQLite (resets on redeploy) |
| Background jobs | Disabled (no Redis/Celery on free tier) |

**Limitations for testing:**
- Service **sleeps after ~15 minutes** of no traffic (first visit may take 30–60s to wake)
- Data may reset when you redeploy
- Real hospital device monitoring still needs a server on the hospital LAN

---

## Step 1 — Push code to GitHub

1. Create a GitHub repository (e.g. `hitms`).
2. Push the **`hitms`** folder as the repo root:

```powershell
cd "D:\final v2\hitms"
git init
git add .
git commit -m "Prepare HITMS for Render free hosting"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/hitms.git
git push -u origin main
```

---

## Step 2 — Deploy on Render

1. Go to [https://render.com](https://render.com) and sign up (GitHub login works).
2. Click **New +** → **Blueprint**.
3. Connect your GitHub repo.
4. Render detects `render.yaml` automatically.
5. Click **Apply** to deploy.

Wait 5–10 minutes for the first Docker build.

---

## Step 3 — Open the app

Your app URL will look like:

`https://hitms-xxxx.onrender.com`

- **Web UI:** open that URL in a browser  
- **API docs:** `https://hitms-xxxx.onrender.com/api/docs/`  
- **Health check:** `https://hitms-xxxx.onrender.com/api/v1/health/`

### Default test accounts

| Username | Password | Role |
|----------|----------|------|
| `itadmin` | `ChangeMe123!` | IT Administrator |
| `superadmin` | `ChangeMe123!` | Super Administrator |

Change passwords after first login in production.

---

## Manual deploy (without Blueprint)

If Blueprint is not available:

1. **New +** → **Web Service**
2. Connect GitHub repo
3. Settings:
   - **Runtime:** Docker
   - **Dockerfile path:** `Dockerfile.render`
   - **Plan:** Free
   - **Health check path:** `/api/v1/health/`
4. Environment variables:

| Key | Value |
|-----|-------|
| `DJANGO_SETTINGS_MODULE` | `hitms.settings.render` |
| `USE_SQLITE` | `true` |
| `USE_INMEMORY_CHANNELS` | `true` |
| `DJANGO_SECRET_KEY` | *(generate random string)* |
| `SNMP_ENCRYPTION_KEY` | *(generate random string)* |

---

## Test the build locally (optional)

With Git Bash or WSL:

```bash
cd hitms
bash scripts/render_build.sh
cd backend
gunicorn hitms.wsgi:application --bind 0.0.0.0:8000
```

Open **http://localhost:8000**

Or with Docker:

```bash
cd hitms
docker build -f Dockerfile.render -t hitms-render .
docker run -p 8000:8000 -e PORT=8000 hitms-render
```

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| First page load very slow | Free tier was sleeping — wait ~60s |
| 502 after deploy | Check Render logs; ensure build finished |
| Login fails | Redeploy triggers `seed_data` — use `itadmin` / `ChangeMe123!` |
| Blank page | Check Render logs for missing `spa/` build |
| API works but UI blank | Rebuild — frontend must copy into `backend/spa/` |

---

## Alternative: Railway

1. Go to [https://railway.app](https://railway.app)
2. **New Project** → **Deploy from GitHub**
3. Use the same `Dockerfile.render`
4. Set the same environment variables
5. Railway gives ~$5 free credits/month (enough for light testing)

---

## When you move to real hospital use

Use the on-premise guide instead:

`docs/HOSPITAL_NETWORK_DEPLOYMENT.md`

That setup uses PostgreSQL, Redis, Celery, and runs inside the hospital network so agents and SNMP can reach devices.
