# Auto Paper Trader — External Setup, Tools & Deployment Guide

This guide walks you through every external tool, account registration, API key/credential setup, and cloud hosting option required to build, run, and deploy **Auto Paper Trader**.

> **Security Rule:** Never commit `keys.txt` or `.env` to GitHub. Keep `keys.txt` strictly on your local machine (or encrypted password manager) and load all secrets into your app via `.env` and `shared/constants/keys.py`.

---

## 1. Local Workspace & GitHub Repository Setup

### 1.1 Folder Structure & Git Initialization
1. Create the root `auto-paper-trader/` folder and subdirectories (`ui/`, `backend/`, `jobs/`, `shared/constants/`, `data/reports/`, `docs/`, `docker/`, `scripts/`, `infra/`).
2. Place `auto_paper_project_plan.md`, `instructions.md`, `README.md`, and `GUIDE.md` in the root folder.
3. Add `keys.txt` and `.env` to your `.gitignore` file immediately so credentials are never tracked by Git:
   ```text
   .env
   keys.txt
   .venv/
   __pycache__/
   *.py[cod]
   node_modules/
   ui/dist/
   data/reports/*.xlsx
   data/*.db
   ```

### 1.2 Connect VS Code to GitHub (GUI Method)
1. Press `Ctrl + Shift + P` in VS Code and run **`Git: Set User Name`** → enter your GitHub display name.
2. Press `Ctrl + Shift + P` and run **`Git: Set User Email`** → enter your GitHub account email.
3. Open **Source Control** (`Ctrl + Shift + G`) and click **Publish to GitHub**.
4. Authorize VS Code in your browser, select **Publish to GitHub private repository**, and confirm only safe documentation/config files are checked before clicking **OK**.

---

## 2. VS Code & CodeGPT Extension Setup

### 2.1 Install & Configure CodeGPT
1. Open VS Code **Extensions** (`Ctrl + Shift + X`), search for **CodeGPT** (by Daniel San), and click **Install**.
2. Click the **CodeGPT icon** in the left Activity Bar.
3. Choose your AI Provider (e.g., OpenAI, Anthropic, Google Gemini, OpenRouter, or Groq):
   - **Google Gemini (Free / Paid API Key):** Visit [Google AI Studio](https://aistudio.google.com/apikey) → click **Create API key** → copy the key.
   - **OpenAI:** Visit [OpenAI Platform API Keys](https://platform.openai.com/api-keys) → **Create new secret key**.
   - **Anthropic:** Visit [Anthropic Console](https://console.anthropic.com/settings/keys) → **Create Key**.
4. Paste your chosen LLM API key into CodeGPT's **API Key** settings box and select a strong coding model (e.g., `gemini-2.5-pro`, `claude-3-7-sonnet`, or `gpt-4o`).
5. Save the key inside `keys.txt` under `CODEGPT_LLM_API_KEY`.

### 2.2 How to Execute `instructions.md`
1. Open CodeGPT in **Agent / Composer** mode so it can create files and execute terminal verification commands.
2. Copy **Step 1** from `instructions.md` and paste it into CodeGPT.
3. Wait until CodeGPT completes the **Mandatory Verification Gate** at the bottom of Step 1.
4. Commit your progress in VS Code Source Control (`feat: complete step 1`) before pasting **Step 2**.

---

## 3. Database Setup (Free Cloud PostgreSQL — Choose One)

**PostgreSQL is the single source of truth.** Choose **Neon** (recommended for 1 GB storage + instant auto-wake) or **Supabase** (500 MB storage, pauses after 7 days of inactivity).

### Option A: Neon PostgreSQL (Recommended — 1 GB Free, No Credit Card)
1. Go to [neon.tech](https://neon.tech) and click **Sign Up** (sign in with GitHub).
2. Click **Create a project**:
   - **Project Name:** `auto-paper-trader`
   - **Region:** `Asia Pacific (Singapore)` (`aws-ap-southeast-1`) for low latency from India.
3. On the project dashboard, locate the **Connection Details** widget, switch the driver dropdown to **Connection string**, and copy the URI:
   ```text
   postgresql://neondb_owner:password@ep-xxxx.ap-southeast-1.aws.neon.tech/neondb?sslmode=require
   ```
4. Convert the prefix for Python SQLAlchemy Async (`asyncpg`) by replacing `postgresql://` with `postgresql+asyncpg://` and `?sslmode=require` with `?ssl=require`:
   ```text
   postgresql+asyncpg://neondb_owner:password@ep-xxxx.ap-southeast-1.aws.neon.tech/neondb?ssl=require
   ```
5. Save this URI into `keys.txt` and `.env` as `DATABASE_URL`.

### Option B: Supabase PostgreSQL (500 MB Free, Mumbai Region)
1. Go to [supabase.com](https://supabase.com) and sign in with GitHub.
2. Click **New Project**:
   - **Name:** `auto-paper-trader`
   - **Database Password:** Generate a strong password and save it in `keys.txt`.
   - **Region:** `South Asia (Mumbai)` (`ap-south-1`).
3. Navigate to **Project Settings (Gear Icon) → Database → Connection string → URI**.
4. Select **Session mode (Port 5432)**, copy the string, and replace `postgresql://` with `postgresql+asyncpg://`:
   ```text
   postgresql+asyncpg://postgres.[project-ref]:[password]@aws-0-ap-south-1.pooler.supabase.com:5432/postgres
   ```
5. Save this URI into `keys.txt` and `.env` as `DATABASE_URL`.

---

## 4. Market Data Providers (No Paid API Keys Needed)

All primary market data feeds configured in this architecture use free public endpoints—no paid market data subscriptions are required:

| Market | Library / Provider | Registration / Key Required? | Notes |
| :--- | :--- | :--- | :--- |
| **NSE Daily (`1d`+)** | `nselib` → `nsepython` | **None** (Public NSE endpoints) | Automatic fallback chain in `market_data_service.py` |
| **NSE Intraday (`15m`–`4h`)** | `yfinance` | **None** (Public Yahoo Finance) | Uses `.NS` suffix (`RELIANCE.NS`) & `^NSEI` index map |
| **Crypto (`15m`–`3d`)** | `ccxt` (`binance`) | **None** for public OHLCV candles | Optional `BINANCE_API_KEY` only if adding private endpoints later |

---

## 5. JWT Secret & App Security Keys

Generate a cryptographically secure `SECRET_KEY` for signing JWT login tokens (`ADMIN`, `TRADER`, `VIEWER` roles):

1. Open your VS Code PowerShell terminal and run:
   ```powershell
   python -c "import secrets; print(secrets.token_hex(32))"
   ```
2. Copy the 64-character output string into `keys.txt` and `.env` under `JWT_SECRET_KEY`.

---

## 6. Always-On Cloud Hosting (Access UI from Any Browser)

Because `APScheduler` runs 15-minute background jobs, avoid serverless platforms that sleep after 15 minutes (like Render free web services). Use one of these two always-on options:

### Option A: Oracle Cloud Always Free VM (100% Always-On, 12 GB RAM, 200 GB Disk)
1. Register at [cloud.oracle.com](https://www.oracle.com/cloud/free/) (requires a credit/debit card for identity verification; stays `$0` unless you manually upgrade).
2. Create an **Ubuntu 22.04 / 24.04 Compute Instance** (select `VM.Standard.A1.Flex` with 2 OCPUs / 12 GB RAM, or `VM.Standard.E2.1.Micro`).
3. Download your SSH private key (`.key`) during creation and save its path in `keys.txt`.
4. In Oracle **Virtual Cloud Network (VCN) → Security Lists**, add Ingress Rules for TCP ports `80`, `443`, `5173`, and `8000`.
5. SSH into your VM, install Docker & Docker Compose, clone your private GitHub repo, copy your `.env` file, and run:
   ```bash
   docker compose up --build -d
   ```
6. Open `http://<YOUR-VM-PUBLIC-IP>:5173` from any laptop or mobile browser.

### Option B: Hugging Face Docker Space + Neon Postgres (No Credit Card Required)
1. Create a free account at [huggingface.co](https://huggingface.co).
2. Click **New Space** → name it `auto-paper-trader` → select **Docker** as the Space SDK → set visibility to **Private**.
3. Go to **Space Settings → Variables and secrets** and add `DATABASE_URL` (your Neon URI), `JWT_SECRET_KEY`, and `EXTERNAL_DATA_API_KEY`.
4. Push your single-container build to the Space repository to access the dashboard via HTTPS from any browser.

---

## 7. Future Extensibility Credentials (Optional Later)

When you are ready to enable broker adapters or mobile notifications (`BaseBrokerAdapter` / `BaseNotifier`), register at these portals and fill in the matching slots in `keys.txt`:
- **Telegram Bot Alerts (Free):** Open Telegram → message `@BotFather` → send `/newbot` → copy `TELEGRAM_BOT_TOKEN`, then message `@userinfobot` to get your `TELEGRAM_CHAT_ID`.
- **Zerodha Kite Connect:** [developers.kite.trade](https://developers.kite.trade)
- **Angel One SmartAPI:** [smartapi.angelbroking.com](https://smartapi.angelbroking.com)
- **Upstox Developer:** [account.upstox.com/developer/apps](https://account.upstox.com/developer/apps)
- **Binance API:** [binance.com/en/my/settings/api-management](https://www.binance.com/en/my/settings/api-management)