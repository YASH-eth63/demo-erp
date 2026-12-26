"""Public front page (/): HR first, then the rest of the ERP, then the demo login.

Guests see only counts and the fixed sample catalogue, never records.
"""

import frappe
from frappe.utils import getdate, nowdate

from rnd_demo.demo import login_info
from rnd_demo.demo_data import catalogue as C

no_cache = 1


def _count(doctype, filters=None):
	try:
		return frappe.db.count(doctype, filters or {})
	except Exception:
		return 0


def get_context(context):
	today = getdate(nowdate())
	context.no_header = 1
	context.no_breadcrumbs = 1
	context.title = "R&D store.in ERP: HR, payroll and business software"
	context.description = "Employees, attendance, leave and payroll, with sales, stock and GST accounts, in one system."
	context.logged_in = frappe.session.user != "Guest"
	context.demo = login_info()
	context.stats = {
		"employees": _count("Employee", {"status": "Active"}),
		"present": _count("Attendance", {"attendance_date": today, "docstatus": 1, "status": ["in", ["Present", "Work From Home", "Half Day"]]}),
		"on_leave": _count("Leave Application", {"status": "Approved", "docstatus": 1, "from_date": ["<=", today], "to_date": [">=", today]}),
		"products": _count("Item", {"disabled": 0}),
		"invoices": _count("Sales Invoice", {"docstatus": 1}),
	}
	context.avatars = [C.AVATAR.format(i) for i in (2, 5, 9, 12, 20, 25)]
	context.products = [
		{"img": C.IMG.format(code), "name": name, "group": group, "price": sell}
		for code, name, group, _h, _b, sell, _q, _d in C.ITEMS
		if code in ("laptop", "office_chair", "smartwatch", "sofa", "monitor", "desk", "headphones", "table_lamp")
	]
	context.year = today.year
