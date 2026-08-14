# user_growth_app

Frappe custom app for tracking user activation/churn events, with a growth report and a big-screen dashboard.

## What’s included

| Item | Notes |
|---|---|
| DocType: `User Service Log` | Stores activation/churn events (and related fields). |
| Mock data | Seeded automatically via `after_install` in `install.py` when the app is installed. |
| Script Report: `User Growth Report` | Monthly new/churn/net growth/cumulative active/churn rate/MRR delta + chart. |
| Desk Page: `user-growth-dashboard` | KPI cards + 12-month trend + region/channel/plan distribution donuts, dark big-screen style, auto refresh every 30s. |

## Pages to check (after starting the bench)

- DocType list: `/app/user-service-log`
- Report: `/app/query-report/User Growth Report`
- Dashboard Page: `/app/user-growth-dashboard`

## Run locally (two terminals)

Keep the dev server running in one terminal and run one-off commands in another.

### Terminal 1

```bash
cd ~/frappe-bench
source env/bin/activate
bench start
```

### Terminal 2

```bash
cd ~/frappe-bench
source env/bin/activate

bench --site dev.local migrate
bench --site dev.local clear-cache
bench --site dev.local console
```

Open Desk:
- `http://dev.local:8000/app` (or `http://127.0.0.1:8000/app`)

## Install option A: Docker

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

## Install option B: Local bench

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

## Troubleshooting

### “App user_growth_app not in apps.txt”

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

### Frappe v15 `pypika` resolver issue

Some environments fail to resolve Frappe’s `pypika` URL dependency. This app pins the recommended commit in `requirements.txt`. If needed, install it manually:

```bash
pip install pypika@git+https://github.com/frappe/pypika.git@2c50e6142b2d61d2d243e466fdd5dc03b3d918f2
```

## Mock Data Seeding

Mock data is seeded automatically after app installation via:
- `hooks.py` → `after_install = "user_growth_app.install.after_install"`
- `install.py` generates ~12 months of sample events.

If records already exist in `User Service Log`, seeding is skipped to avoid duplicates.

## Admin password

Don’t commit or share an admin password.

To set/reset it locally:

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
