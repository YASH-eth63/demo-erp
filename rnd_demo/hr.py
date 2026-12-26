"""Data for the HR dashboard (/app/rnd-hr).

Every block checks the user's own read permission first; a block the user
may not read comes back empty and the page hides it. Counts use the
standard HRMS doctypes, so the page works on any site, demo or not.
"""

import frappe
from frappe.utils import add_days, getdate, nowdate


def _can(doctype: str) -> bool:
	return bool(frappe.db.exists("DocType", doctype)) and frappe.has_permission(doctype, "read")


@frappe.whitelist()
def dashboard_data(company: str | None = None) -> dict:
	today = getdate(nowdate())
	company = company or frappe.defaults.get_user_default("Company")
	emp_filters = {"status": "Active"}
	if company:
		emp_filters["company"] = company

	data = {"company": company, "today": str(today)}

	if _can("Employee"):
		active = frappe.get_all(
			"Employee",
			filters=emp_filters,
			fields=["name", "employee_name", "designation", "department", "image", "date_of_joining",
				"date_of_birth", "gender", "cell_number", "company_email", "personal_email"],
			order_by="employee_name asc",
			limit_page_length=0,
		)
		data["headcount"] = len(active)
		month_start = today.replace(day=1)
		data["new_joiners"] = sum(1 for e in active if e.date_of_joining and getdate(e.date_of_joining) >= month_start)

		dept = {}
		for e in active:
			label = (e.department or "Unassigned").rsplit(" - ", 1)[0]
			dept[label] = dept.get(label, 0) + 1
		data["departments"] = sorted(dept.items(), key=lambda kv: -kv[1])

		data["employees"] = [
			{
				"name": e.name,
				"employee_name": e.employee_name,
				"designation": e.designation,
				"department": (e.department or "").rsplit(" - ", 1)[0],
				"image": e.image,
				"date_of_joining": str(e.date_of_joining or ""),
				"email": e.company_email or e.personal_email,
			}
			for e in active
		]
		data["celebrations"] = _celebrations(active, today)

	if _can("Attendance"):
		start = add_days(today, -13)
		rows = frappe.db.sql(
			"""select attendance_date, status, count(*) as n
			from `tabAttendance`
			where docstatus = 1 and attendance_date between %s and %s
			{company}
			group by attendance_date, status""".format(company="and company = %s" if company else ""),
			(start, today, company) if company else (start, today),
			as_dict=True,
		)
		days = [add_days(start, i) for i in range(14)]
		series = {"Present": [0] * 14, "Absent": [0] * 14, "On Leave": [0] * 14, "Work From Home": [0] * 14}
		for r in rows:
			idx = (getdate(r.attendance_date) - getdate(start)).days
			if r.status == "Half Day":
				series["Present"][idx] += r.n
			elif r.status in series:
				series[r.status][idx] += r.n
		data["attendance"] = {"labels": [d.strftime("%d %b") for d in map(getdate, days)], "series": series}
		today_rows = {r.status: r.n for r in rows if getdate(r.attendance_date) == today}
		data["present_today"] = today_rows.get("Present", 0) + today_rows.get("Work From Home", 0) + today_rows.get("Half Day", 0)

	if _can("Leave Application"):
		leave_filters = {"docstatus": ["<", 2], "from_date": ["<=", today], "to_date": [">=", today], "status": "Approved"}
		if company:
			leave_filters["company"] = company
		data["on_leave_today"] = frappe.db.count("Leave Application", leave_filters)
		open_filters = {"status": "Open", "docstatus": 0}
		if company:
			open_filters["company"] = company
		data["leave_requests"] = frappe.get_all(
			"Leave Application",
			filters=open_filters,
			fields=["name", "employee", "employee_name", "leave_type", "from_date", "to_date", "total_leave_days"],
			order_by="from_date asc",
			limit_page_length=6,
		)
		images = {e["name"]: e["image"] for e in data.get("employees", [])}
		for row in data["leave_requests"]:
			row["image"] = images.get(row.employee)
			row["from_date"], row["to_date"] = str(row.from_date), str(row.to_date)

	return data


def _celebrations(employees, today, days_ahead=30):
	out = []
	for e in employees:
		for kind, value in (("Birthday", e.date_of_birth), ("Work anniversary", e.date_of_joining)):
			if not value:
				continue
			value = getdate(value)
			if kind == "Work anniversary" and value.year >= today.year:
				continue
			try:
				nxt = value.replace(year=today.year)
			except ValueError:  # 29 February
				nxt = value.replace(year=today.year, day=28)
			if nxt < today:
				try:
					nxt = nxt.replace(year=today.year + 1)
				except ValueError:
					nxt = nxt.replace(year=today.year + 1, day=28)
			delta = (nxt - today).days
			if delta <= days_ahead:
				out.append({
					"employee_name": e.employee_name,
					"image": e.image,
					"kind": kind,
					"date": str(nxt),
					"in_days": delta,
					"years": nxt.year - value.year if kind == "Work anniversary" else None,
				})
	return sorted(out, key=lambda r: r["in_days"])[:6]
