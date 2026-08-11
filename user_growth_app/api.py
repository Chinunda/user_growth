# Copyright (c) 2026, Candidate and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import getdate, today, add_months


@frappe.whitelist()
def get_dashboard_data():
	"""为 用户增长数据大屏 (User Growth Dashboard Page) 提供聚合数据。"""

	totals = frappe.db.sql(
		"""
		select
			sum(case when event_type = 'Activated' then 1 else 0 end) as total_activated,
			sum(case when event_type = 'Churned' then 1 else 0 end) as total_churned
		from `tabUser Service Log`
		""",
		as_dict=True,
	)[0]

	total_active = (totals.total_activated or 0) - (totals.total_churned or 0)

	this_month_start = getdate(today()).replace(day=1)
	month_stats = frappe.db.sql(
		"""
		select
			sum(case when event_type = 'Activated' then 1 else 0 end) as new_users,
			sum(case when event_type = 'Churned' then 1 else 0 end) as churned_users
		from `tabUser Service Log`
		where event_date >= %(start)s
		""",
		{"start": this_month_start},
		as_dict=True,
	)[0]

	new_users = month_stats.new_users or 0
	churned_users = month_stats.churned_users or 0
	churn_rate = round((churned_users / total_active) * 100, 2) if total_active else 0

	# last 12 months trend
	trend = frappe.db.sql(
		"""
		select
			date_format(event_date, '%%Y-%%m') as month,
			sum(case when event_type = 'Activated' then 1 else 0 end) as new_users,
			sum(case when event_type = 'Churned' then 1 else 0 end) as churned_users
		from `tabUser Service Log`
		where event_date >= %(start)s
		group by month
		order by month asc
		""",
		{"start": add_months(today(), -12)},
		as_dict=True,
	)

	region_dist = frappe.db.sql(
		"""
		select region, count(*) as cnt
		from `tabUser Service Log`
		where event_type = 'Activated' and region is not null and region != ''
		group by region
		order by cnt desc
		""",
		as_dict=True,
	)

	channel_dist = frappe.db.sql(
		"""
		select channel, count(*) as cnt
		from `tabUser Service Log`
		where event_type = 'Activated' and channel is not null and channel != ''
		group by channel
		order by cnt desc
		""",
		as_dict=True,
	)

	plan_dist = frappe.db.sql(
		"""
		select plan, count(*) as cnt
		from `tabUser Service Log`
		where event_type = 'Activated' and plan is not null and plan != ''
		group by plan
		order by cnt desc
		""",
		as_dict=True,
	)

	return {
		"total_active": total_active,
		"new_users_this_month": new_users,
		"churned_users_this_month": churned_users,
		"churn_rate": churn_rate,
		"trend": trend,
		"region_dist": region_dist,
		"channel_dist": channel_dist,
		"plan_dist": plan_dist,
		"generated_at": frappe.utils.now(),
	}
