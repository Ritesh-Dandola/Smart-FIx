# Cloud Deployment & Monitoring Guide

## 1. Cloud Provisioning (GCP)
1. **Managed Database:** Create a Cloud SQL for PostgreSQL 16 instance (`smartfix-db`) and database `smartfix_db`.
2. **Container Registry:** Create an Artifact Registry Docker repository `smartfix`.
3. **Budget & Cost Controls:** Configure a GCP Billing Budget alert at 50%, 80%, and 100% of monthly threshold.
4. **IAM Least Privilege:** Create a CI/CD service account with `roles/run.developer`, `roles/artifactregistry.writer`, and `roles/cloudsql.client`.
5. **Backend Deployment:** Deploy `smartfix-backend` to Cloud Run with `--set-env-vars` for `DATABASE_URL`, `JWT_SECRET_KEY`, and `CORS_ORIGINS`.
6. **Frontend Deployment:** Build `frontend/` with `VITE_API_BASE_URL=<Cloud Run HTTPS URL>` and deploy `dist/` to Firebase Hosting (HTTPS enabled by default).

## 2. GitHub Secrets Required for CI/CD
- `GCP_SA_KEY`: Service account JSON key
- `GCP_PROJECT_ID`: GCP Project ID
- `GCP_REGION`: e.g., `us-central1`
- `PROD_DATABASE_URL`: Cloud SQL PostgreSQL connection string
- `PROD_JWT_SECRET`: Production JWT signing secret
- `PROD_FRONTEND_URL`: Public HTTPS frontend URL for CORS
- `PROD_BACKEND_URL`: Public HTTPS backend URL for `/health` verification

## 3. Uptime Monitoring (UptimeRobot)
- Monitor Type: **HTTP(s)**
- URL: `https://<your-backend-url>/health`
- Interval: **5 minutes**
- Alert Contacts: Support team email / Slack webhook on 2 consecutive failures (`503 Service Unavailable` or timeout).
