# Copyright (c) 2026, Candidate and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class UserServiceLog(Document):
	def validate(self):
		self.validate_churn_remarks()
		self.set_mrr_sign()

	def validate_churn_remarks(self):
		"""流失事件必须填写原因，便于后续的流失分析。"""
		if self.event_type == "Churned" and not self.remarks:
			frappe.throw("流失事件（Churned）必须填写备注 / 流失原因，便于后续分析。")

	def set_mrr_sign(self):
		"""开通/升级为正向收入影响，流失/降级为负向收入影响。"""
		if not self.mrr:
			return
		self.mrr = abs(self.mrr)
		if self.event_type in ("Churned", "Downgrade", "Downgraded"):
			self.mrr = -self.mrr
