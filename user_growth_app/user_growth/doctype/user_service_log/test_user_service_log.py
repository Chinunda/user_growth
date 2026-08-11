# Copyright (c) 2026, Candidate and contributors
# For license information, please see license.txt

import frappe
from frappe.tests.utils import FrappeTestCase


class TestUserServiceLog(FrappeTestCase):
	def test_churn_requires_remarks(self):
		doc = frappe.get_doc({
			"doctype": "User Service Log",
			"user_name": "测试用户",
			"event_type": "Churned",
			"event_date": frappe.utils.today(),
		})
		with self.assertRaises(frappe.ValidationError):
			doc.insert()

	def test_mrr_sign_on_churn(self):
		doc = frappe.get_doc({
			"doctype": "User Service Log",
			"user_name": "测试用户2",
			"event_type": "Churned",
			"event_date": frappe.utils.today(),
			"remarks": "价格敏感，转向竞品",
			"mrr": 199,
		}).insert()
		self.assertEqual(doc.mrr, -199)
		doc.delete()
