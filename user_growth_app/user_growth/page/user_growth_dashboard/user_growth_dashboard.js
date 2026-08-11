// Copyright (c) 2026, Candidate and contributors
// For license information, please see license.txt

frappe.pages["user-growth-dashboard"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: "用户增长数据大屏",
		single_column: true,
	});

	new UserGrowthDashboard(page);
};

class UserGrowthDashboard {
	constructor(page) {
		this.page = page;
		this.charts = {};
		this.refresh_interval = 30; // seconds
		this.build_layout();
		this.add_toolbar();
		this.fetch_and_render();
		this.start_auto_refresh();
	}

	build_layout() {
		this.page.main.addClass("ugd-page");
		this.page.main.html(`
			<div class="ugd-wrapper">
				<div class="ugd-cards">
					<div class="ugd-card" data-key="total_active">
						<div class="ugd-card-label">累计活跃用户</div>
						<div class="ugd-card-value" id="ugd-total-active">--</div>
					</div>
					<div class="ugd-card" data-key="new_users">
						<div class="ugd-card-label">本月新增</div>
						<div class="ugd-card-value ugd-positive" id="ugd-new-users">--</div>
					</div>
					<div class="ugd-card" data-key="churned_users">
						<div class="ugd-card-label">本月流失</div>
						<div class="ugd-card-value ugd-negative" id="ugd-churned-users">--</div>
					</div>
					<div class="ugd-card" data-key="churn_rate">
						<div class="ugd-card-label">本月流失率</div>
						<div class="ugd-card-value" id="ugd-churn-rate">--</div>
					</div>
				</div>
				<div class="ugd-charts-row">
					<div class="ugd-chart-box ugd-chart-wide">
						<div class="ugd-chart-title">近12个月 新增 / 流失 趋势</div>
						<div id="ugd-trend-chart"></div>
					</div>
				</div>
				<div class="ugd-charts-row">
					<div class="ugd-chart-box">
						<div class="ugd-chart-title">用户地区分布</div>
						<div id="ugd-region-chart"></div>
					</div>
					<div class="ugd-chart-box">
						<div class="ugd-chart-title">获取渠道分布</div>
						<div id="ugd-channel-chart"></div>
					</div>
					<div class="ugd-chart-box">
						<div class="ugd-chart-title">套餐分布</div>
						<div id="ugd-plan-chart"></div>
					</div>
				</div>
				<div class="ugd-footer">
					数据更新于 <span id="ugd-updated-at">--</span> · 每 ${this.refresh_interval} 秒自动刷新
				</div>
			</div>
		`);
		this.inject_style();
	}

	add_toolbar() {
		this.page.set_primary_action("立即刷新", () => this.fetch_and_render(), "refresh");
	}

	start_auto_refresh() {
		this._timer = setInterval(() => this.fetch_and_render(), this.refresh_interval * 1000);
		$(document).on("page-change", () => {
			if (frappe.get_route()[0] !== "user-growth-dashboard" && this._timer) {
				clearInterval(this._timer);
			}
		});
	}

	fetch_and_render() {
		frappe.call({
			method: "user_growth_app.api.get_dashboard_data",
			callback: (r) => {
				if (!r.message) return;
				this.render(r.message);
			},
		});
	}

	render(data) {
		$("#ugd-total-active").text(this.fmt(data.total_active));
		$("#ugd-new-users").text("+" + this.fmt(data.new_users_this_month));
		$("#ugd-churned-users").text("-" + this.fmt(data.churned_users_this_month));
		$("#ugd-churn-rate").text(data.churn_rate + "%");
		$("#ugd-updated-at").text(frappe.datetime.str_to_user(data.generated_at));

		this.render_trend_chart(data.trend);
		this.render_donut("ugd-region-chart", "region", data.region_dist);
		this.render_donut("ugd-channel-chart", "channel", data.channel_dist);
		this.render_donut("ugd-plan-chart", "plan", data.plan_dist);
	}

	render_trend_chart(trend) {
		const labels = trend.map((t) => t.month);
		const new_users = trend.map((t) => t.new_users);
		const churned = trend.map((t) => t.churned_users);

		const el = document.getElementById("ugd-trend-chart");
		el.innerHTML = "";
		this.charts.trend = new frappe.Chart(el, {
			data: {
				labels,
				datasets: [
					{ name: "新增用户", values: new_users, chartType: "bar" },
					{ name: "流失用户", values: churned, chartType: "line" },
				],
			},
			type: "axis-mixed",
			height: 260,
			colors: ["#5ee7c8", "#ff6b6b"],
			axisOptions: { xAxisMode: "tick" },
		});
	}

	render_donut(el_id, key, rows) {
		const el = document.getElementById(el_id);
		el.innerHTML = "";
		if (!rows || !rows.length) {
			el.innerHTML = '<div class="ugd-empty">暂无数据</div>';
			return;
		}
		this.charts[el_id] = new frappe.Chart(el, {
			data: {
				labels: rows.map((r) => r[key]),
				datasets: [{ values: rows.map((r) => r.cnt) }],
			},
			type: "donut",
			height: 220,
			colors: ["#5ee7c8", "#5b9bff", "#ffcb5e", "#ff8a5e", "#c792ea", "#66d9e8", "#f78fb3", "#a0e57a"],
		});
	}

	fmt(n) {
		return frappe.utils.commify(n || 0);
	}

	inject_style() {
		if (document.getElementById("ugd-style")) return;
		const style = document.createElement("style");
		style.id = "ugd-style";
		style.innerHTML = `
			.ugd-page .page-head, .ugd-page .page-form { background: transparent; }
			.ugd-wrapper {
				background: radial-gradient(circle at top, #0f2340 0%, #060b17 70%);
				color: #e6f1ff;
				padding: 24px;
				border-radius: 8px;
				min-height: 80vh;
				font-family: "Segoe UI", "PingFang SC", sans-serif;
			}
			.ugd-cards {
				display: grid;
				grid-template-columns: repeat(4, 1fr);
				gap: 16px;
				margin-bottom: 24px;
			}
			.ugd-card {
				background: linear-gradient(145deg, rgba(255,255,255,0.06), rgba(255,255,255,0.02));
				border: 1px solid rgba(94, 231, 200, 0.25);
				border-radius: 10px;
				padding: 18px 20px;
				text-align: center;
			}
			.ugd-card-label { font-size: 13px; opacity: 0.7; margin-bottom: 8px; letter-spacing: 1px; }
			.ugd-card-value { font-size: 32px; font-weight: 700; color: #5ee7c8; }
			.ugd-card-value.ugd-positive { color: #5ee7c8; }
			.ugd-card-value.ugd-negative { color: #ff6b6b; }
			.ugd-charts-row {
				display: grid;
				grid-template-columns: repeat(3, 1fr);
				gap: 16px;
				margin-bottom: 16px;
			}
			.ugd-charts-row:first-of-type { grid-template-columns: 1fr; }
			.ugd-chart-box {
				background: rgba(255,255,255,0.03);
				border: 1px solid rgba(255,255,255,0.08);
				border-radius: 10px;
				padding: 16px;
			}
			.ugd-chart-title { font-size: 14px; opacity: 0.75; margin-bottom: 8px; }
			.ugd-empty { text-align: center; opacity: 0.5; padding: 60px 0; }
			.ugd-footer { text-align: right; font-size: 12px; opacity: 0.5; margin-top: 8px; }
			.ugd-wrapper .chart-container text { fill: #cfe3ff !important; }
		`;
		document.head.appendChild(style);
	}
}
