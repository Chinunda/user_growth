// Copyright (c) 2026, Candidate and contributors
// For license information, please see license.txt

frappe.ui.form.on("User Service Log", {
	refresh(frm) {
		const color_map = {
			"Activated": "green",
			"Upgraded": "blue",
			"Downgraded": "orange",
			"Churned": "red",
		};
		if (frm.doc.event_type) {
			frm.page.set_indicator(frm.doc.event_type, color_map[frm.doc.event_type] || "gray");
		}
	},

	event_type(frm) {
		if (frm.doc.event_type === "Churned" && !frm.doc.remarks) {
			frm.set_df_property("remarks", "reqd", 1);
		} else {
			frm.set_df_property("remarks", "reqd", 0);
		}
	},
});
