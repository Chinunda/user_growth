// Copyright (c) 2026, Candidate and contributors
// For license information, please see license.txt

frappe.query_reports["User Growth Report"] = {
	filters: [
		{
			fieldname: "from_date",
			label: "起始日期",
			fieldtype: "Date",
			default: frappe.datetime.add_months(frappe.datetime.get_today(), -12),
		},
		{
			fieldname: "to_date",
			label: "截止日期",
			fieldtype: "Date",
			default: frappe.datetime.get_today(),
		},
		{
			fieldname: "plan",
			label: "套餐",
			fieldtype: "Select",
			options: "\nFree\nBasic\nPro\nEnterprise",
		},
		{
			fieldname: "channel",
			label: "获取渠道",
			fieldtype: "Select",
			options: "\nOrganic\nReferral\nAds\nPartner",
		},
		{
			fieldname: "region",
			label: "地区",
			fieldtype: "Select",
			options: "\n华北\n华东\n华南\n华中\n西南\n西北\n东北\n海外",
		},
	],
};
