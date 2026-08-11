# Copyright (c) 2026, Candidate and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import getdate, add_months, formatdate


def execute(filters=None):
	filters = filters or {}
	columns = get_columns()
	data, chart = get_data(filters)
	return columns, data, None, chart


def get_columns():
	return [
		{"label": "月份", "fieldname": "month", "fieldtype": "Data", "width": 100},
		{"label": "新增用户 (Activated)", "fieldname": "new_users", "fieldtype": "Int", "width": 150},
		{"label": "流失用户 (Churned)", "fieldname": "churned_users", "fieldtype": "Int", "width": 150},
		{"label": "净增长", "fieldname": "net_growth", "fieldtype": "Int", "width": 100},
		{"label": "期末累计活跃用户", "fieldname": "cumulative_active", "fieldtype": "Int", "width": 150},
		{"label": "月流失率 (%)", "fieldname": "churn_rate", "fieldtype": "Percent", "width": 120},
		{"label": "MRR净变化", "fieldname": "mrr_delta", "fieldtype": "Currency", "width": 120},
	]


def get_data(filters):
	conditions, values = build_conditions(filters)

	rows = frappe.db.sql(
		f"""
		select
			date_format(event_date, '%%Y-%%m') as month,
			event_type,
			count(*) as cnt,
			sum(ifnull(mrr, 0)) as mrr_sum
		from `tabUser Service Log`
		where 1=1 {conditions}
		group by month, event_type
		order by month asc
		""",
		values,
		as_dict=True,
	)

	months = sorted({r.month for r in rows})
	by_month = {m: {"Activated": 0, "Churned": 0, "mrr": 0} for m in months}
	for r in rows:
		if r.event_type in ("Activated", "Churned"):
			by_month[r.month][r.event_type] += r.cnt
		by_month[r.month]["mrr"] += r.mrr_sum or 0

	data = []
	cumulative_active = 0
	for m in months:
		new_users = by_month[m]["Activated"]
		churned = by_month[m]["Churned"]
		net = new_users - churned
		cumulative_active += net
		base_for_churn = max(cumulative_active - net + churned, 1)  # active at start of month
		churn_rate = round((churned / base_for_churn) * 100, 2) if base_for_churn else 0

		data.append({
			"month": m,
			"new_users": new_users,
			"churned_users": churned,
			"net_growth": net,
			"cumulative_active": cumulative_active,
			"churn_rate": churn_rate,
			"mrr_delta": by_month[m]["mrr"],
		})

	chart = {
		"data": {
			"labels": months,
			"datasets": [
				{"name": "新增用户", "values": [d["new_users"] for d in data]},
				{"name": "流失用户", "values": [d["churned_users"] for d in data]},
				{"name": "累计活跃用户", "values": [d["cumulative_active"] for d in data]},
			],
		},
		"type": "line",
		"colors": ["#36a2eb", "#ff6384", "#4bc0c0"],
	}

	return data, chart


def build_conditions(filters):
	conditions = ""
	values = {}

	if filters.get("from_date"):
		conditions += " and event_date >= %(from_date)s"
		values["from_date"] = filters["from_date"]
	if filters.get("to_date"):
		conditions += " and event_date <= %(to_date)s"
		values["to_date"] = filters["to_date"]
	if filters.get("plan"):
		conditions += " and plan = %(plan)s"
		values["plan"] = filters["plan"]
	if filters.get("channel"):
		conditions += " and channel = %(channel)s"
		values["channel"] = filters["channel"]
	if filters.get("region"):
		conditions += " and region = %(region)s"
		values["region"] = filters["region"]

	return conditions, values
