#!/usr/bin/env bash
# Local test of the Render production build (Linux/macOS/Git Bash)
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "==> Building frontend"
cd frontend
npm ci
VITE_API_BASE_URL=/api/v1 npm run build
rm -rf ../backend/spa
mkdir -p ../backend/spa
cp -r dist/* ../backend/spa/

echo "==> Installing backend deps"
cd ../backend
pip install -r requirements.txt

echo "==> Collect static + migrate"
export DJANGO_SETTINGS_MODULE=hitms.settings.render
export USE_SQLITE=true
export USE_INMEMORY_CHANNELS=true
python manage.py collectstatic --noinput
python manage.py migrate --noinput
python manage.py seed_data || true

echo "==> Done. Run: cd backend && gunicorn hitms.wsgi:application --bind 0.0.0.0:8000"
