# user_growth_app

Frappe custom app for managing user activation/churn events, a growth report, and a big-screen dashboard.

## Deliverables (HR Requirement Mapping)

| Requirement | What’s implemented |
|---|---|
| 1) A DocType for user service activation/churn + preset mock data | DocType: `User Service Log` (`user_growth_app/user_growth/doctype/user_service_log`). Mock data is generated automatically via `after_install` in `install.py` when the app is installed. |
| 2) A user growth report (based on #1) | Script Report: `User Growth Report` (monthly new/churn/net growth/cumulative active/churn rate/MRR delta). |
| 3) A big-screen dashboard Page (based on #1) | Desk Page: `user-growth-dashboard` with KPI cards + 12-month trend + region/channel/plan distribution donuts, dark big-screen style, auto refresh every 30s. |

## Preview URLs (after you start the bench)

- DocType list: `/app/user-service-log`
- Report: `/app/query-report/User Growth Report`
- Dashboard Page: `/app/user-growth-dashboard`

## Running Locally (Recommended: Two-Terminal Workflow)

You typically keep the dev server running in one terminal and run commands (migrate/clear-cache/etc.) in another.

### Terminal 1 (keep running)

```bash
cd ~/frappe-bench
source env/bin/activate
bench start
```

### Terminal 2 (one-off commands)

```bash
cd ~/frappe-bench
source env/bin/activate

bench --site dev.local migrate
bench --site dev.local clear-cache
bench --site dev.local console
```

Open Desk:
- `http://dev.local:8000/app` (or `http://127.0.0.1:8000/app`)

## Installation Option A: Docker (Fastest, No Local MariaDB/Redis/Node Setup)

1) Start Frappe Docker:

```bash
git clone https://github.com/frappe/frappe_docker
cd frappe_docker
cp example.env .env
docker compose -f pwd.yml up -d
```

2) Enter container and install this app (push this repo to GitHub/Gitee first):

```bash
docker compose -f pwd.yml exec backend bash
bench get-app https://github.com/<your_account>/user_growth_app
bench --site frontend install-app user_growth_app
bench --site frontend migrate
```

3) Open Desk:
- `http://localhost:8080/app`

## Installation Option B: Local Bench (If You Already Have Dependencies Installed)

1) Create a bench and site:

```bash
pip install frappe-bench
bench init frappe-bench --frappe-branch version-15
cd frappe-bench
bench new-site dev.local
```

2) Get and install the app:

```bash
bench get-app https://github.com/<your_account>/user_growth_app
bench --site dev.local install-app user_growth_app
bench --site dev.local migrate
```

3) Start:

```bash
bench start
```

### If you see: “App user_growth_app not in apps.txt”

Frappe checks the bench-wide app list in `sites/apps.txt`. Ensure it contains both lines:

```bash
cd ~/frappe-bench
printf "frappe\nuser_growth_app\n" > sites/apps.txt
cat sites/apps.txt
```

Then retry:

```bash
bench --site dev.local install-app user_growth_app
```

### If you hit the Frappe v15 `pypika` resolver issue

Some environments fail to resolve Frappe’s `pypika` URL dependency. This app pins the recommended commit in `requirements.txt`. If needed, install it manually:

```bash
pip install pypika@git+https://github.com/frappe/pypika.git@2c50e6142b2d61d2d243e466fdd5dc03b3d918f2
```

## Mock Data Seeding

Mock data is seeded automatically after app installation via:
- `hooks.py` → `after_install = "user_growth_app.install.after_install"`
- `install.py` generates ~12 months of sample events.

If records already exist in `User Service Log`, seeding is skipped to avoid duplicates.

## Admin Password (Do I need to share it?)

No. Do not put any admin password into the repo or share it with HR.

Reviewers can set/reset it locally:

```bash
cd ~/frappe-bench
source env/bin/activate
bench --site dev.local set-admin-password
```

If you’re using Docker, replace the site name accordingly (e.g. `frontend`).

## Project Structure

```
user_growth_app/
├── user_growth_app/
│   ├── hooks.py
│   ├── install.py                 # after_install mock data seeding
│   ├── api.py                     # dashboard aggregation API
│   └── user_growth/
│       ├── doctype/user_service_log/
│       ├── report/user_growth_report/
│       └── page/user_growth_dashboard/
├── setup.py
└── requirements.txt
```
