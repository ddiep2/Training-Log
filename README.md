# Training Log

[![CI](https://github.com/ddiep2/traininglog/actions/workflows/ci.yml/badge.svg)](https://github.com/ddiep2/traininglog/actions/workflows/ci.yml)

Upload Garmin Connect run exports and see weekly mileage and pace trends on a dashboard.

## Live demo

**App:** https://traininglog-cs7l.onrender.com
**API docs:** https://traininglog-api.onrender.com/docs

The backend runs on a free server that sleeps after 15 minutes without visitors, so the first load can take about a minute while it wakes up. Anyone can view the charts. Uploading needs the upload key.

## Built with

Python, FastAPI, SQLAlchemy, PostgreSQL (Neon), React, TypeScript, Vite, Recharts, Docker, pytest, GitHub Actions, Render

## Run the backend

From the `backend` folder (Windows PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API runs at http://127.0.0.1:8000. Check http://127.0.0.1:8000/health, or open http://127.0.0.1:8000/docs for the interactive API docs.

## Run everything with Docker

You need Docker Desktop running. From the project root, the first time only:

```powershell
Copy-Item .env.example .env
```

Then edit `.env` and set a real password. Start the backend and Postgres:

```powershell
docker compose up --build
```

The API is at http://127.0.0.1:8000/health and Postgres is on port 5432. Press Ctrl+C to stop, then remove the containers with:

```powershell
docker compose down
```

Your database data is kept in a Docker volume and survives `down`. Running `docker compose down -v` deletes the volume too, along with all of its data.

## Run the tests

From the `backend` folder, with the virtual environment activated:

```powershell
pytest
```

## Deploying

Three free services, set up in this order:

### 1. Database: Neon

1. Create a project at [neon.tech](https://neon.tech).
2. Copy its connection string. It looks like `postgresql://user:password@ep-....neon.tech/neondb?sslmode=require`. Keep the `?sslmode=require` part: it makes the connection encrypted.

The app creates the `runs` table by itself the first time it starts.

### 2. Backend: Render web service

Create a **Web Service** on [render.com](https://render.com) from this GitHub repo:

- Language: **Docker**
- Root directory: `backend` (Render then finds `backend/Dockerfile`)
- Instance type: **Free**
- Health check path: `/health`
- Environment variables:
  - `DATABASE_URL`: the Neon connection string
  - `ALLOWED_ORIGINS`: the frontend's URL from step 3, e.g. `https://traininglog.onrender.com` (no trailing slash). You can fill this in after step 3.
  - `UPLOAD_TOKEN`: a long random key. Generate one with `python -c "import secrets; print(secrets.token_urlsafe(32))"` and keep it in your password manager.

Render sets `PORT` itself, and the Dockerfile listens on it.

### 3. Frontend: Render static site

Create a **Static Site** from the same repo:

- Root directory: `frontend`
- Build command: `npm ci && npm run build`
- Publish directory: `dist`
- Environment variable `VITE_API_URL`: the backend's URL from step 2, e.g. `https://traininglog-api.onrender.com`

`VITE_API_URL` is built into the page when it's built, so change it and redeploy if the backend URL changes. Never put `UPLOAD_TOKEN` here: everything in the frontend build is public.

Finally, set `ALLOWED_ORIGINS` on the backend to the static site's URL, and fill in the Live demo links above.
