# Auto Paper Trader — Complete Account Registration, API Keys & $0 Deployment Guide

This guide lists every website to register on, exact URLs to generate API keys/tokens, local security rules, and step-by-step instructions to deploy **Auto Paper Trader** at **$0/month permanently**.

> **Security Rule:** Never commit `keys.txt`, `.env`, `backups/`, or Google Service Account JSON files to GitHub. Keep `keys.txt` locally on your machine and load variables via `shared/constants/keys.py` or your cloud dashboard's Environment Variables panel.

---

## 1. Master Directory of Websites to Register & Get Keys

Create free accounts at the portals below (none require paid subscriptions for the free tiers used in this architecture):

| Service | Purpose in Architecture | Registration / Dashboard URL | Keys / Values to Copy |
| :--- | :--- | :--- | :--- |
| **1. GitHub** | Source code repository & CI/CD trigger for Render & Cloudflare | https://github.com/signup · Tokens: https://github.com/settings/tokens | `GITHUB_USERNAME`, `GITHUB_REPO_URL`, `GITHUB_PAT_TOKEN` |
| **2. Turso** | Primary cloud libSQL database (5 GB Free, no sleep) | https://turso.tech · Dashboard: https://app.turso.tech | `DATABASE_URL` (`libsql://...`), `TURSO_AUTH_TOKEN` |
| **3. Render** | Backend FastAPI hosting (750 free hrs/mo, no credit card) | https://dashboard.render.com/register | Deploy URL (`https://<app>.onrender.com`), `CRON_SECRET` |
| **4. cron-job.org** | External 15-minute bar-aligned scheduler (`POST /api/cron/tick`) | https://console.cron-job.org/signup | No external key needed; sends your `CRON_SECRET` in `X-Cron-Secret` header |
| **5. Cloudflare** | Frontend hosting (**Cloudflare Pages**) + 10-yr cold Parquet archive (**R2**) | https://dash.cloudflare.com/sign-up | `CF_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET_NAME` |
| **6. Google Cloud Console** | Google Drive API Service Account for two-stream daily backups | https://console.cloud.google.com · Credentials: https://console.cloud.google.com/apis/credentials | `GOOGLE_DRIVE_CREDENTIALS_JSON`, `GOOGLE_DRIVE_MARKET_FOLDER_ID`, `GOOGLE_DRIVE_LEDGER_FOLDER_ID` |
| **7. Google Drive** | Off-site storage folders for Market Data & User Paper-Trade Ledgers | https://drive.google.com | Folder IDs from browser URL (`/folders/<FOLDER_ID>`) |
| **8. Google AI Studio** *(Optional Dev)* | Free/paid Gemini API key for CodeGPT coding assistant in VS Code | https://aistudio.google.com/apikey | `CODEGPT_LLM_API_KEY` |

---

## 2. Step-by-Step Credential Setup Instructions

### 2.1 Local Workspace & `.gitignore` Protection
Ensure your root `.gitignore` includes:
```text
.env
keys.txt
backups/
backend/backups/
.venv/
__pycache__/
*.py[cod]
node_modules/
ui/dist/
data/*.db
```

### 2.2 Turso Database Setup (5 GB Free Tier)
1. Sign up at https://app.turso.tech using your GitHub account.
2. Click **Create Database**:
   - **Name:** `neel-paper-trader`
   - **Region:** Choose the nearest Asia region (e.g., `ap-south` Mumbai or `ap-southeast` Singapore).
3. Copy the **Database URL** (starts with `libsql://neel-paper-trader-<org>.turso.io`) and save it as `DATABASE_URL`.
4. Click **Create Token** -> select **Read & Write** (No expiration) -> copy the JWT string and save it as `TURSO_AUTH_TOKEN`.

### 2.3 Google Drive Two-Stream Backup Setup
1. **Create Two Folders in Google Drive** (https://drive.google.com):
   - Create folder `NeelTrader_Market_Data` -> open it and copy the ID after `/folders/` in the URL -> save as `GOOGLE_DRIVE_MARKET_FOLDER_ID`.
   - Create folder `NeelTrader_User_Ledger` -> open it and copy the ID after `/folders/` in the URL -> save as `GOOGLE_DRIVE_LEDGER_FOLDER_ID`.
2. **Create a Google Cloud Service Account:**
   - Open https://console.cloud.google.com and create a project (e.g., `neel-trader-backups`).
   - Go to **APIs & Services -> Library** (https://console.cloud.google.com/apis/library), search for **Google Drive API**, and click **Enable**.
   - Go to **APIs & Services -> Credentials** (https://console.cloud.google.com/apis/credentials) -> **Create Credentials -> Service Account** (e.g., `paper-trader-backup-bot`).
   - Open the newly created Service Account -> **Keys** tab -> **Add Key -> Create new key -> JSON** -> download the `.json` file.
   - Copy the service account email (`...@...iam.gserviceaccount.com`) from that JSON file.
3. **Share Both Drive Folders with the Service Account:**
   - In Google Drive, right-click `NeelTrader_Market_Data` -> **Share** -> paste the service account email -> set role to **Editor** -> click **Share**.
   - Repeat for `NeelTrader_User_Ledger`.
4. **Store Credentials:**
   - Minify the downloaded JSON into a single line and save it in `keys.txt` / Render Env Vars as `GOOGLE_DRIVE_CREDENTIALS_JSON`.

### 2.4 Cloudflare Pages (Frontend) & Cloudflare R2 (10-Year Cold Archive)
1. Log in at https://dash.cloudflare.com.
2. **Frontend (Cloudflare Pages):**
   - Go to **Workers & Pages -> Create -> Pages -> Connect to Git** -> select your repository.
   - Set **Root directory:** `ui`, **Build command:** `npm run build`, **Build output directory:** `dist`.
   - Add Environment Variable `VITE_API_URL` pointing to your Render backend URL (`https://neel-auto-paper-trader-api.onrender.com`).
3. **Cold Parquet Archive (Cloudflare R2 — 10 GB Free):**
   - Go to **R2 Object Storage -> Create bucket** -> name it `neel-trader-cold-parquet`.
   - Go to **Manage R2 API Tokens -> Create API token** (Object Read & Write) -> copy `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, and your S3 endpoint (`https://<ACCOUNT_ID>.r2.cloudflarestorage.com`).

### 2.5 Generate Local Security Secrets (`JWT_SECRET_KEY` & `CRON_SECRET`)
Run this in PowerShell to generate two 64-character random hex secrets:
```powershell
python -c "import secrets; print('JWT_SECRET_KEY=' + secrets.token_hex(32)); print('CRON_SECRET=' + secrets.token_hex(32))"
```
Save both values in `keys.txt` and your Render environment variables.

---

## 3. Backend Deployment (Render Free) & External Scheduler (`cron-job.org`)

### 3.1 Deploy Backend on Render Free (`render.yaml`)
1. Push your repository (including `render.yaml`) to GitHub.
2. Log in to https://dashboard.render.com -> **New + -> Blueprint** (or **Web Service**) -> connect your GitHub repo.
3. Confirm settings match `render.yaml`:
   - **Root Directory:** `backend`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 1`
   - **Plan:** `Free`
4. Under **Environment**, add:
   - `DATABASE_URL`
   - `TURSO_AUTH_TOKEN`
   - `CRON_SECRET`
   - `JWT_SECRET_KEY`
   - `GOOGLE_DRIVE_CREDENTIALS_JSON`
   - `GOOGLE_DRIVE_MARKET_FOLDER_ID`
   - `GOOGLE_DRIVE_LEDGER_FOLDER_ID`
5. Deploy and verify `https://<your-render-service>.onrender.com/health` returns `{"status": "ok"}`.

### 3.2 Configure 15-Minute Bar-Aligned Cron Job on `cron-job.org`
1. Sign up at https://console.cron-job.org/signup and click **Create Cronjob**.
2. **Title:** `Auto Paper Trader 15m Tick`
3. **URL:** `https://<your-render-service>.onrender.com/api/cron/tick`
4. **Execution Schedule:** Custom cron expression `0,15,30,45 * * * *` (or every 15 minutes; Render cold-starts in ~30s and processes the latest settled bar idempotently).
5. **Advanced -> Request Method:** `POST`
6. **Advanced -> Headers:** Add header `X-Cron-Secret` with the exact `CRON_SECRET` configured on Render.
7. Enable the job and verify execution logs show HTTP `200` responses.

---

## 4. Market Data Feeds (Zero Registration Needed)

| Market | Provider / Library | Auth Required | Notes |
| :--- | :--- | :--- | :--- |
| **NSE Stocks & Indexes** | `yfinance` / `nselib` | None | Uses `.NS` suffix (`RELIANCE.NS`) and `^NSEI` index mappings |
| **Crypto Pairs** | `yfinance` / `ccxt` | None | Public OHLCV candles (`BTC-USD` / `BTCUSDT`) |

---

## 5. Optional Future Extensibility Portals (Live Brokers & Alerts)
- **Telegram Bot Alerts (Free):** Message `@BotFather` in Telegram (`/newbot`) for `TELEGRAM_BOT_TOKEN` and `@userinfobot` for `TELEGRAM_CHAT_ID`
- **Zerodha Kite Connect:** https://developers.kite.trade
- **Angel One SmartAPI:** https://smartapi.angelbroking.com
- **Upstox Developer:** https://account.upstox.com/developer/apps
- **Binance API:** https://www.binance.com/en/my/settings/api-management