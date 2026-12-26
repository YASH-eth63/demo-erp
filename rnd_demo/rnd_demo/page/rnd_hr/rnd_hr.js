// HR Dashboard — /app/rnd-hr
//
//   hero (company, date, quick actions)
//   4 key figures: headcount, present today, on leave today, new this month
//   attendance, last 14 days (stacked bars)  |  people by department (donut)
//   leave requests waiting                   |  birthdays and anniversaries
//   employee directory (search + department filter, avatar cards)
//
// Data: rnd_demo.hr.dashboard_data. A block the user may not read comes back
// empty and is hidden here.

frappe.pages["rnd-hr"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({ parent: wrapper, title: __("HR Dashboard"), single_column: true });
	wrapper.rnd_hr = new RnDHR(page);
};

frappe.pages["rnd-hr"].on_page_show = function (wrapper) {
	if (wrapper.rnd_hr) wrapper.rnd_hr.refresh();
};

const RND_HR_COLORS = { Present: "#1f3a8a", "Work From Home": "#5b93ff", "On Leave": "#c9a24a", Absent: "#e0567a" };
const RND_HR_DONUT = ["#1f3a8a", "#c9a24a", "#3fb68b", "#5b93ff", "#e0567a", "#8b5cf6", "#14b8a6", "#f59e0b", "#64748b"];

class RnDHR {
	constructor(page) {
		this.page = page;
		this.data = null;
		this.filter = { text: "", dept: "" };
		$(page.wrapper).addClass("rnd-hr-page");
		page.set_secondary_action(__("Refresh"), () => this.refresh(), "refresh");
		page.set_primary_action(__("Add employee"), () => frappe.new_doc("Employee"), "add");
		this.$root = $(this.skeleton()).appendTo(page.main);
		this.bind();
	}

	esc(v) {
		return frappe.utils.escape_html(v == null ? "" : String(v));
	}

	icon(key) {
		return window.rnd_glass_icon ? window.rnd_glass_icon(key) : "";
	}

	skeleton() {
		return `
<div class="rnd-hr">
	<section class="rnd-hr-hero">
		<div>
			<p class="rnd-hr-eyebrow">${__("People")}</p>
			<h2 class="rnd-hr-title">${__("Your team today")}</h2>
			<p class="rnd-hr-sub"></p>
		</div>
		<div class="rnd-hr-quick">
			<a class="rnd-hr-q" href="/app/attendance/new">${this.icon("attendance")}<span>${__("Mark attendance")}</span></a>
			<a class="rnd-hr-q" href="/app/leave-application/new">${this.icon("leaves")}<span>${__("Apply for leave")}</span></a>
			<a class="rnd-hr-q" href="/app/expense-claim/new">${this.icon("expense")}<span>${__("Expense claim")}</span></a>
			<a class="rnd-hr-q" href="/app/job-opening">${this.icon("recruitment")}<span>${__("Hiring")}</span></a>
		</div>
	</section>
	<div class="rnd-hr-kpis" aria-live="polite"></div>
	<div class="rnd-hr-row">
		<section class="rnd-hr-card rnd-hr-wide" data-block="attendance">
			<header><h3>${__("Attendance")}</h3><p class="rnd-hr-note">${__("Last 14 days")}</p></header>
			<div class="rnd-hr-chart rnd-hr-att"></div>
		</section>
		<section class="rnd-hr-card" data-block="departments">
			<header><h3>${__("By department")}</h3><p class="rnd-hr-note">${__("Active employees")}</p></header>
			<div class="rnd-hr-chart rnd-hr-dept"></div>
		</section>
	</div>
	<div class="rnd-hr-row">
		<section class="rnd-hr-card rnd-hr-wide" data-block="leave_requests">
			<header><h3>${__("Leave requests")}</h3><a class="rnd-hr-more" href="/app/leave-application?status=Open">${__("View all")}</a></header>
			<div class="rnd-hr-leaves"></div>
		</section>
		<section class="rnd-hr-card" data-block="celebrations">
			<header><h3>${__("Celebrations")}</h3><p class="rnd-hr-note">${__("Next 30 days")}</p></header>
			<div class="rnd-hr-cele"></div>
		</section>
	</div>
	<section class="rnd-hr-card" data-block="employees">
		<header>
			<h3>${__("Employees")}</h3>
			<div class="rnd-hr-tools">
				<input type="search" class="form-control rnd-hr-search" placeholder="${__("Search by name or role")}" aria-label="${__("Search employees")}">
				<select class="form-control rnd-hr-deptsel" aria-label="${__("Department")}"></select>
			</div>
		</header>
		<div class="rnd-hr-people"></div>
	</section>
</div>`;
	}

	bind() {
		this.$root.on("input", ".rnd-hr-search", frappe.utils.debounce((e) => {
			this.filter.text = (e.target.value || "").toLowerCase();
			this.render_people();
		}, 150));
		this.$root.on("change", ".rnd-hr-deptsel", (e) => {
			this.filter.dept = e.target.value;
			this.render_people();
		});
	}

	refresh() {
		frappe.call("rnd_demo.hr.dashboard_data").then((r) => {
			this.data = r.message || {};
			this.render();
		});
	}

	render() {
		const d = this.data;
		const date = frappe.datetime.str_to_user(d.today);
		this.$root.find(".rnd-hr-sub").text([d.company, date].filter(Boolean).join(" · "));
		this.render_kpis();
		this.toggle("attendance", d.attendance);
		this.toggle("departments", d.departments && d.departments.length);
		this.toggle("leave_requests", d.leave_requests);
		this.toggle("celebrations", d.celebrations);
		this.toggle("employees", d.employees);
		this.render_attendance();
		this.render_departments();
		this.render_leaves();
		this.render_celebrations();
		this.render_dept_select();
		this.render_people();
	}

	toggle(block, show) {
		this.$root.find(`[data-block="${block}"]`).toggle(!!show);
	}

	render_kpis() {
		const d = this.data;
		const cards = [
			{ key: "headcount", label: __("Headcount"), icon: "users", route: "/app/employee?status=Active" },
			{ key: "present_today", label: __("Present today"), icon: "attendance", route: "/app/attendance" },
			{ key: "on_leave_today", label: __("On leave today"), icon: "leaves", route: "/app/leave-application?status=Approved" },
			{ key: "new_joiners", label: __("Joined this month"), icon: "recruitment", route: "/app/employee" },
		].filter((c) => d[c.key] !== undefined);
		const total = d.headcount || 0;
		this.$root.find(".rnd-hr-kpis").html(cards.map((c) => {
			const v = d[c.key] || 0;
			const pct = c.key !== "headcount" && total ? Math.round((v * 100) / total) : null;
			return `<a class="rnd-hr-kpi" href="${c.route}">
				<span class="rnd-hr-kpi-ico">${this.icon(c.icon)}</span>
				<span class="rnd-hr-kpi-body">
					<span class="rnd-hr-kpi-label">${c.label}</span>
					<span class="rnd-hr-kpi-value">${format_number(v, null, 0)}</span>
					${pct !== null ? `<span class="rnd-hr-kpi-bar" aria-hidden="true"><i style="width:${Math.min(pct, 100)}%"></i></span><span class="rnd-hr-kpi-pct">${__("{0}% of team", [pct])}</span>` : `<span class="rnd-hr-kpi-pct">${__("Active employees")}</span>`}
				</span>
			</a>`;
		}).join(""));
	}

	render_attendance() {
		const a = this.data.attendance;
		if (!a) return;
		const names = ["Present", "Work From Home", "On Leave", "Absent"];
		const datasets = names.map((n) => ({ name: __(n), values: a.series[n] || [], chartType: "bar" }));
		const $el = this.$root.find(".rnd-hr-att").empty();
		new frappe.Chart($el[0], {
			type: "bar",
			height: 250,
			data: { labels: a.labels, datasets },
			colors: names.map((n) => RND_HR_COLORS[n]),
			barOptions: { stacked: 1, spaceRatio: 0.45 },
			axisOptions: { xIsSeries: 1, shortenYAxisNumbers: 1 },
		});
	}

	render_departments() {
		const rows = this.data.departments;
		if (!rows || !rows.length) return;
		const top = rows.slice(0, 8);
		const rest = rows.slice(8).reduce((s, r) => s + r[1], 0);
		if (rest) top.push([__("Other"), rest]);
		const $el = this.$root.find(".rnd-hr-dept").empty();
		new frappe.Chart($el[0], {
			type: "donut",
			height: 200,
			data: { labels: top.map((r) => r[0]), datasets: [{ values: top.map((r) => r[1]) }] },
			colors: RND_HR_DONUT,
		});
		// Frappe Charts squeezes long department names into one line; list them below instead.
		$el.append(`<ul class="rnd-hr-legend">${top.map((r, i) => `<li><i style="background:${RND_HR_DONUT[i % RND_HR_DONUT.length]}"></i><span>${this.esc(r[0])}</span><b>${r[1]}</b></li>`).join("")}</ul>`);
	}

	avatar(name, image, size = "medium") {
		// "" not null: a null image makes frappe.avatar fall back to the
		// signed-in user's own picture.
		return frappe.get_avatar(`avatar-${size}`, name || "?", image || "");
	}

	render_leaves() {
		const rows = this.data.leave_requests;
		if (!rows) return;
		const $el = this.$root.find(".rnd-hr-leaves");
		if (!rows.length) {
			$el.html(`<p class="rnd-hr-empty">${__("No leave requests waiting.")}</p>`);
			return;
		}
		$el.html(`<ul class="rnd-hr-list">${rows.map((r) => `
			<li>
				${this.avatar(r.employee_name, r.image)}
				<div class="rnd-hr-li-main">
					<a href="/app/leave-application/${encodeURIComponent(r.name)}" class="rnd-hr-li-title">${this.esc(r.employee_name)}</a>
					<span class="rnd-hr-li-sub">${this.esc(__(r.leave_type))} · ${frappe.datetime.str_to_user(r.from_date)} – ${frappe.datetime.str_to_user(r.to_date)}</span>
				</div>
				<span class="rnd-hr-pill">${__("{0} days", [format_number(r.total_leave_days, null, 1)])}</span>
			</li>`).join("")}</ul>`);
	}

	render_celebrations() {
		const rows = this.data.celebrations;
		if (!rows) return;
		const $el = this.$root.find(".rnd-hr-cele");
		if (!rows.length) {
			$el.html(`<p class="rnd-hr-empty">${__("Nothing in the next 30 days.")}</p>`);
			return;
		}
		$el.html(`<ul class="rnd-hr-list">${rows.map((r) => {
			const when = r.in_days === 0 ? __("Today") : r.in_days === 1 ? __("Tomorrow") : __("In {0} days", [r.in_days]);
			const what = r.kind === "Birthday" ? __("Birthday") : __("{0} years at work", [r.years]);
			return `<li>
				${this.avatar(r.employee_name, r.image)}
				<div class="rnd-hr-li-main">
					<span class="rnd-hr-li-title">${this.esc(r.employee_name)}</span>
					<span class="rnd-hr-li-sub">${what}</span>
				</div>
				<span class="rnd-hr-pill ${r.in_days === 0 ? "is-today" : ""}">${when}</span>
			</li>`;
		}).join("")}</ul>`);
	}

	render_dept_select() {
		const rows = this.data.departments || [];
		const $s = this.$root.find(".rnd-hr-deptsel");
		$s.html(`<option value="">${__("All departments")}</option>` +
			rows.map((r) => `<option value="${this.esc(r[0])}">${this.esc(r[0])} (${r[1]})</option>`).join(""));
		$s.val(this.filter.dept);
	}

	render_people() {
		const all = (this.data && this.data.employees) || [];
		const { text, dept } = this.filter;
		const rows = all.filter((e) =>
			(!dept || (e.department || "Unassigned") === dept) &&
			(!text || `${e.employee_name} ${e.designation || ""}`.toLowerCase().includes(text)));
		const $el = this.$root.find(".rnd-hr-people");
		if (!rows.length) {
			$el.html(`<p class="rnd-hr-empty">${__("No employees match.")}</p>`);
			return;
		}
		$el.html(rows.slice(0, 60).map((e) => `
			<a class="rnd-hr-person" href="/app/employee/${encodeURIComponent(e.name)}">
				${this.avatar(e.employee_name, e.image, "large")}
				<span class="rnd-hr-p-name">${this.esc(e.employee_name)}</span>
				<span class="rnd-hr-p-role">${this.esc(e.designation || "")}</span>
				<span class="rnd-hr-p-dept">${this.esc(e.department || "")}</span>
			</a>`).join("") +
			(rows.length > 60 ? `<p class="rnd-hr-empty">${__("Showing 60 of {0}. Search to narrow down.", [rows.length])}</p>` : ""));
	}
}
