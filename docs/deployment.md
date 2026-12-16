# Cloud Deployment & Monitoring Guide

## Option A: 100% Free-Tier Deployment (No Credit Card Required)
You can deploy SmartFix publicly at zero cost using free-tier PaaS/SaaS providers:
1. **PostgreSQL Database (Neon or Supabase Free Tier):**
   - Create a free PostgreSQL database and copy the `postgresql+psycopg2://...` connection string.
2. **Backend API (Render Free Web Service):**
   - Connect your GitHub repo (`backend/` root directory or Docker runtime).
   - Set environment variables: `DATABASE_URL`, `JWT_SECRET_KEY`, `CORS_ORIGINS`.
   - Start command: `alembic upgrade head && python -m app.seed && uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
3. **Frontend SPA (Vercel or Netlify Free Tier):**
   - Connect your GitHub repo (`frontend/` root directory).
   - Set `VITE_API_BASE_URL` to your Render backend HTTPS URL.
   - Build command: `npm run build` | Output directory: `dist`.
4. **Uptime Monitoring (UptimeRobot Free Tier):**
   - Monitor Type: **HTTP(s)** | URL: `https://<your-backend-url>/health` | Interval: **5 minutes**.

---

## Option B: Google Cloud Platform (GCP) Production Setup
1. **Managed Database:** Create a Cloud SQL for PostgreSQL 16 instance (`smartfix-db`) and database `smartfix_db`.
2. **Container Registry:** Create an Artifact Registry Docker repository `smartfix`.
3. **Budget & Cost Controls:** Configure a GCP Billing Budget alert at 50%, 80%, and 100% of monthly threshold.
4. **IAM Least Privilege:** Create a CI/CD service account with `roles/run.developer`, `roles/artifactregistry.writer`, and `roles/cloudsql.client`.
5. **Backend Deployment:** Deploy `smartfix-backend` to Cloud Run with `--set-env-vars` for `DATABASE_URL`, `JWT_SECRET_KEY`, and `CORS_ORIGINS`.
6. **Frontend Deployment:** Build `frontend/` with `VITE_API_BASE_URL=<Cloud Run HTTPS URL>` and deploy `dist/` to Firebase Hosting (HTTPS enabled by default).

### GitHub Secrets & Variable for Option B
- Repository Variable: `ENABLE_GCP_DEPLOY=true`
- Secrets: `GCP_SA_KEY`, `GCP_PROJECT_ID`, `GCP_REGION`, `PROD_DATABASE_URL`, `PROD_JWT_SECRET`, `PROD_FRONTEND_URL`, `PROD_BACKEND_URL`
