# Copyright (c) 2026, Candidate and contributors
# For license information, please see license.txt

"""
在 `bench --site <site> install-app user_growth_app` 完成后，
自动生成一批模拟(mock)用户服务开通/流失数据，
用于直接体验 Report 和 大屏 Page 的效果，无需手工录入。
"""

import random
from datetime import timedelta

import frappe
from frappe.utils import add_days, today, getdate

FIRST_NAMES = ["王", "李", "张", "刘", "陈", "杨", "赵", "黄", "周", "吴", "徐", "孙", "马", "朱", "胡"]
LAST_NAMES = ["伟", "芳", "娜", "秀英", "敏", "静", "丽", "强", "磊", "军", "洋", "勇", "艳", "杰", "涛"]
PLANS = ["Free", "Basic", "Pro", "Enterprise"]
PLAN_WEIGHTS = [0.35, 0.30, 0.25, 0.10]
CHANNELS = ["Organic", "Referral", "Ads", "Partner"]
REGIONS = ["华北", "华东", "华南", "华中", "西南", "西北", "东北", "海外"]
CHURN_REASONS = [
	"价格敏感，转向竞品",
	"功能未满足业务需求",
	"使用频率低，主动注销",
	"公司业务调整，不再需要",
	"客服响应不及时",
	"预算削减",
]

MRR_BY_PLAN = {"Free": 0, "Basic": 99, "Pro": 299, "Enterprise": 999}


def after_install():
	frappe.msgprint("正在生成用户增长模拟数据...", alert=True)
	create_mock_service_logs()
	frappe.db.commit()
	print("user_growth_app: mock data seeded.")


def create_mock_service_logs(months=12, base_new_users_per_month=40):
	if frappe.db.count("User Service Log") > 0:
		# already seeded (e.g. re-running install-app), skip
		return

	random.seed(42)
	start = getdate(add_days(today(), -months * 30))
	active_users = []  # track "currently active" mock users so churn events reference real ones

	day_cursor = start
	end = getdate(today())

	idx = 0
	while day_cursor <= end:
		# every day, small chance of events; scaled so ~base_new_users_per_month per 30 days
		daily_new = _poisson_like(base_new_users_per_month / 30)
		for _ in range(daily_new):
			idx += 1
			name = random.choice(FIRST_NAMES) + random.choice(LAST_NAMES)
			plan = random.choices(PLANS, weights=PLAN_WEIGHTS)[0]
			user = {
				"user_name": f"{name}{idx:04d}",
				"email": f"user{idx:04d}@example.com",
				"plan": plan,
				"channel": random.choice(CHANNELS),
				"region": random.choice(REGIONS),
			}
			_insert_log(user, "Activated", day_cursor, plan)
			active_users.append(user)

		# churn: ~4% of currently active users per month -> convert to daily probability
		if active_users:
			daily_churn_prob = 0.04 / 30
			for user in list(active_users):
				if random.random() < daily_churn_prob:
					_insert_log(
						user, "Churned", day_cursor, user["plan"],
						remarks=random.choice(CHURN_REASONS),
					)
					active_users.remove(user)
				elif random.random() < 0.01:
					# occasional upgrade
					plans_order = ["Free", "Basic", "Pro", "Enterprise"]
					cur_idx = plans_order.index(user["plan"])
					if cur_idx < len(plans_order) - 1:
						user["plan"] = plans_order[cur_idx + 1]
						_insert_log(user, "Upgraded", day_cursor, user["plan"])

		day_cursor = add_days(day_cursor, 1)


def _poisson_like(lam):
	"""Cheap approximation without numpy: random count around lam."""
	if lam <= 0:
		return 0
	base = int(lam)
	frac = lam - base
	return base + (1 if random.random() < frac else 0)


def _insert_log(user, event_type, event_date, plan, remarks=None):
	mrr = MRR_BY_PLAN.get(plan, 0)
	doc = frappe.get_doc({
		"doctype": "User Service Log",
		"user_name": user["user_name"],
		"email": user["email"],
		"event_type": event_type,
		"event_date": event_date,
		"plan": plan,
		"channel": user["channel"],
		"region": user["region"],
		"mrr": mrr if mrr else None,
		"remarks": remarks,
	})
	doc.flags.ignore_permissions = True
	doc.flags.ignore_mandatory = True
	doc.insert(ignore_permissions=True)
