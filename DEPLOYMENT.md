# QUANTARA — Production Deployment Guide

This guide explains how to deploy **QUANTARA — Quantitative AI Evaluation** cleanly to production using **MongoDB Atlas** (database), **Render / Railway** (FastAPI backend), and **Vercel / Netlify** (React + Vite frontend).

> **Security First:** Never commit `backend/.env`, `frontend/.env.local`, or `backend/quantara.db` to GitHub. All three are excluded in `.gitignore`.

---

## 1. Pre-Deployment Checklist

- [x] MongoDB Atlas cluster active with migrated records (`simulation_runs`, `arena_comparisons`, `adaptive_recommendations`, `evaluation_reports`).
- [x] `backend/.env` configured with `APP_ENV=production`, `DEBUG=false`, `MONGODB_URI`, `MONGODB_DB_NAME=quantara`, and production `CORS_ORIGINS`.
- [x] `frontend/src/services/api.js` reads `VITE_API_BASE_URL` for production API requests.
- [x] `frontend/vercel.json` configured so React Router paths (`/lab`, `/arena`, `/reports`, etc.) work on direct browser refresh.
- [x] Health-check endpoints `/api/health` and `/healthz` perform a live MongoDB Atlas `ping`.

---

## 2. Database Setup (MongoDB Atlas)

1. In MongoDB Atlas → **Security → Network Access**:
   - Remove any temporary `0.0.0.0/0` rule once your backend host has a static outbound IP, **or** add your backend provider's outbound IP addresses.
2. In **Security → Database Access**:
   - Ensure your database user only has `readWrite` permissions on the `quantara` database.

---

## 3. Deploy the Backend (FastAPI on Render or Railway)

1. Push your repository to GitHub (excluding `.env` and `quantara.db`).
2. Create a new **Web Service** pointing to the `backend/` root directory (or repo root with `cd backend`):
   - **Build Command:**
     ```bash
     pip install -r requirements.txt
     ```
   - **Start Command:**
     ```bash
     uvicorn app.main:app --host 0.0.0.0 --port $PORT
     ```
   - **Health Check Path:** `/api/health` (or `/healthz`)
3. Add these **Environment Variables** in your hosting dashboard:
   - `APP_NAME=QUANTARA API`
   - `APP_ENV=production`
   - `DEBUG=false`
   - `MONGODB_URI=<your-mongodb-atlas-srv-uri>`
   - `MONGODB_DB_NAME=quantara`
   - `CORS_ORIGINS=https://<your-deployed-frontend-domain>`
   - `LLM_PROVIDER=none` *(or `openai` / `gemini` with your API key)*
   - `SEED_SAMPLE_DATA=true`

---

## 4. Deploy the Frontend (React + Vite on Vercel)

1. Create a new project in **Vercel** and set the **Root Directory** to `frontend`.
2. **Build Settings:**
   - **Framework Preset:** Vite
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
3. Add this **Environment Variable** in Vercel:
   - `VITE_API_BASE_URL=https://<your-deployed-backend-domain>` *(no trailing slash)*
4. Deploy! `frontend/vercel.json` automatically handles SPA routing for all 8 pages.

---

## 5. Post-Deployment Verification

1. Open `https://<your-backend-domain>/api/health` and confirm:
   - `"status": "ok"`
   - `"environment": "production"`
   - `"database_connected": true`
2. Open `https://<your-frontend-domain>` and verify:
   - All 8 pages load cleanly via sidebar navigation and direct URL refresh.
   - Launching a simulation in **Simulation Lab** persists to MongoDB Atlas and appears in **Overview**, **Live Simulation**, **Failure Analysis**, and **Reports**.

---

## Local Production Preview Commands

**Backend:**
```powershell
cd backend
.\.venv\Scripts\uvicorn.exe app.main:app --host 127.0.0.1 --port 8000
```

**Frontend build & preview:**
```powershell
cd frontend
npm run build
npm run preview -- --host 127.0.0.1 --port 4173
```
