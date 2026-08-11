# user_growth_app

Frappe 自定义 App：用户服务开通/流失数据管理、增长分析报表与数据大屏。

## 交付物对照

| 要求 | 实现 |
|---|---|
| 1. 用户服务开通/流失单据（含 mock 数据） | Doctype `User Service Log`（`user_growth_app/user_growth/doctype/user_service_log`），`install.py` 的 `after_install` 钩子在装应用后自动生成约一年的模拟数据 |
| 2. 用户增长数据报表 | Script Report `User Growth Report`（按月新增/流失/净增长/累计活跃/流失率/MRR变化） |
| 3. 用户增长数据大屏 | Page `user-growth-dashboard`：4 张指标卡 + 12个月趋势图 + 地区/渠道/套餐三个环形图，深色大屏风格，30 秒自动刷新 |

## 快速本地搭建（两种方式任选其一）

### 方式一：Docker（推荐，最快，无需本地装 MariaDB/Redis/Node）

```bash
git clone https://github.com/frappe/frappe_docker
cd frappe_docker
cp example.env .env
docker compose -f pwd.yml up -d
# 等待约 1-2 分钟数据库初始化完成后，浏览器打开 http://localhost:8080
# 默认账号：Administrator / admin
```

进入运行中的容器安装本 app（先把本仓库 push 到 GitHub/Gitee）：

```bash
docker compose -f pwd.yml exec backend bash
bench get-app https://github.com/<你的账号>/user_growth_app
bench --site frontend install-app user_growth_app
bench --site frontend migrate
```

### 方式二：本地 bench（如已具备 Python3.10+/Node18+/MariaDB/Redis 环境）

```bash
pip install frappe-bench
bench init frappe-bench --frappe-branch version-15
cd frappe-bench
bench new-site dev.local
bench get-app https://github.com/<你的账号>/user_growth_app
bench --site dev.local install-app user_growth_app
bench start
```

## 启用调试 / 开发者模式

```bash
bench --site <site名> set-config developer_mode 1
bench --site <site名> set-config allow_tests 1
bench --site <site名> clear-cache
bench restart   # docker 环境下可 docker compose restart
```

开启 `developer_mode` 后：
- Doctype / Report / Page 的改动会直接写回本地代码文件（而不是只存数据库），便于版本控制；
- `bench start` 以开发模式运行，前端资源自动 build/reload；
- 报错会展示完整 Python Traceback（Desk 右上角错误日志 / 浏览器 console）。

调试代码可用 `bench --site <site名> console` 进入交互式 Python shell 直接调用/断点排查，
或在 VS Code 中通过 `bench` 的 `--attach-debugger` 方式挂调试器。

## 效果预览路径

- 单据列表：`/app/user-service-log`
- 报表：`/app/query-report/User Growth Report`
- 大屏：`/app/user-growth-dashboard`

## 目录结构

```
user_growth_app/
├── user_growth_app/
│   ├── hooks.py
│   ├── install.py                 # after_install 生成 mock 数据
│   ├── api.py                     # 大屏用的聚合数据接口
│   └── user_growth/
│       ├── doctype/user_service_log/
│       ├── report/user_growth_report/
│       └── page/user_growth_dashboard/
├── setup.py
└── requirements.txt
```
