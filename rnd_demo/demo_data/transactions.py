"""Date-relative demo activity: sales, purchases, payments, attendance, leave.

Runs after base.py at install, and again every night after the golden
snapshot is restored (scripts/reset_demo.sh), so "today" on the dashboards
is always today. The random generator is seeded, so a given day always
produces the same data.
"""

import random

import frappe
from frappe.utils import add_days, add_months, getdate, nowdate

from rnd_demo.demo_data import catalogue as C
from rnd_demo.demo_data.base import log


def _company():
	return frappe.db.get_default("rnd_demo_company") or frappe.db.get_single_value("Global Defaults", "default_company")


def _warehouse(company):
	return frappe.db.get_value("Warehouse", {"company": company, "is_group": 0, "warehouse_name": "Stores"}) or \
		frappe.db.get_value("Warehouse", {"company": company, "is_group": 0})


def _taxes(doctype, company):
	"""India Compliance's normal in-state GST template (not the reverse-charge one)."""
	sales = doctype in ("Sales Invoice", "Sales Order", "Quotation")
	tmpl_dt = "Sales Taxes and Charges Template" if sales else "Purchase Taxes and Charges Template"
	title = "Output GST In-state" if sales else "Input GST In-state"
	return frappe.db.get_value(tmpl_dt, {"company": company, "disabled": 0, "title": title})


RATES = {c: (buy, sell) for c, _n, _g, _h, buy, sell, _q, _d in C.ITEMS}


def _code(c):
	return c.upper().replace("_", "-")


def _working_days(start, end, holidays):
	d = getdate(start)
	while d <= getdate(end):
		if d not in holidays:
			yield d
		d = add_days(d, 1)


# ---------------------------------------------------------------- selling / buying
def _invoice(doctype, company, party, posting_date, lines, rng, submit=True):
	is_sales = doctype == "Sales Invoice"
	doc = frappe.get_doc({
		"doctype": doctype,
		"company": company,
		"customer" if is_sales else "supplier": party,
		"posting_date": posting_date,
		"set_posting_time": 1,
		"due_date": add_days(posting_date, 30),
		"update_stock": 1,
		"set_warehouse": _warehouse(company),
		"selling_price_list" if is_sales else "buying_price_list": "Standard Selling" if is_sales else "Standard Buying",
		"items": [{"item_code": _code(c), "qty": q, "rate": RATES[c][1 if is_sales else 0]} for c, q in lines],
	})
	if not is_sales:
		doc.bill_no = f"SUP-{rng.randint(10000, 99999)}"
		doc.bill_date = posting_date
	tmpl = _taxes(doctype, company)
	if tmpl:
		doc.taxes_and_charges = tmpl
		doc.set_taxes()
	doc.set_missing_values()
	doc.insert(ignore_permissions=True)
	if submit:
		doc.submit()
	return doc


def _pay(inv, rng):
	from erpnext.accounts.doctype.payment_entry.payment_entry import get_payment_entry

	pe = get_payment_entry(inv.doctype, inv.name)
	pe.posting_date = max(getdate(inv.posting_date), add_days(inv.posting_date, rng.randint(3, 25)))
	if getdate(pe.posting_date) > getdate(nowdate()):
		pe.posting_date = nowdate()
	pe.reference_no = f"UTR{rng.randint(10**9, 10**10 - 1)}"
	pe.reference_date = pe.posting_date
	pe.insert(ignore_permissions=True)
	pe.submit()


def sales_and_purchases(company, rng, months=6):
	today = getdate(nowdate())
	start = add_months(today.replace(day=1), -(months - 1))
	electronics = [c for c, *_r in C.ITEMS if _r[1] in ("Electronics", "Automation")]
	furniture = [c for c, *_r in C.ITEMS if _r[1] == "Office Furniture"]
	customers = [c for c, _g in C.CUSTOMERS]
	suppliers = {"Electronics": [], "Furniture": [], "Automation": []}
	for name, kind in C.SUPPLIERS:
		suppliers[kind].append(name)

	n_si = n_pi = 0
	for m in range(months):
		month_start = add_months(start, m)
		last_day = min(add_days(add_months(month_start, 1), -1), today)
		span = (getdate(last_day) - getdate(month_start)).days
		growth = 1 + m * 0.12  # sales grow month on month
		for _ in range(int(rng.randint(6, 9) * growth)):
			date = add_days(month_start, rng.randint(0, span))
			pool = electronics if rng.random() < 0.6 else furniture
			lines = [(c, rng.randint(1, 6)) for c in rng.sample(pool, rng.randint(1, 3))]
			inv = _invoice("Sales Invoice", company, rng.choice(customers), date, lines, rng)
			n_si += 1
			if (today - getdate(date)).days > 20 and rng.random() < 0.8:
				_pay(inv, rng)
		for _ in range(rng.randint(2, 4)):
			date = add_days(month_start, rng.randint(0, span))
			kind = rng.choice(["Electronics", "Furniture", "Automation"])
			pool = furniture if kind == "Furniture" else [c for c, *_r in C.ITEMS if _r[1] == ("Automation" if kind == "Automation" else "Electronics")]
			lines = [(c, rng.randint(5, 20)) for c in rng.sample(pool, min(len(pool), rng.randint(2, 4)))]
			inv = _invoice("Purchase Invoice", company, rng.choice(suppliers[kind]), date, lines, rng)
			n_pi += 1
			if (today - getdate(date)).days > 15 and rng.random() < 0.85:
				_pay(inv, rng)
		frappe.db.commit()

	# a few drafts and open orders, so the lists have something to act on
	for _ in range(3):
		lines = [(c, rng.randint(1, 4)) for c in rng.sample(electronics + furniture, 2)]
		_invoice("Sales Invoice", company, rng.choice(customers), today, lines, rng, submit=False)
	for i in range(4):
		so = frappe.get_doc({
			"doctype": "Sales Order", "company": company, "customer": rng.choice(customers),
			"transaction_date": add_days(today, -i * 3), "delivery_date": add_days(today, 7 + i * 4),
			"set_warehouse": _warehouse(company),
			"selling_price_list": "Standard Selling", "taxes_and_charges": _taxes("Sales Order", company),
			"items": [{"item_code": _code(c), "qty": rng.randint(2, 10), "rate": RATES[c][1]} for c in rng.sample(electronics + furniture, 2)],
		})
		if so.taxes_and_charges:
			so.set_taxes()
		so.insert(ignore_permissions=True)
		so.submit()
	for i in range(3):
		q = frappe.get_doc({
			"doctype": "Quotation", "company": company, "quotation_to": "Customer", "party_name": rng.choice(customers),
			"transaction_date": add_days(today, -i * 2), "valid_till": add_days(today, 15),
			"selling_price_list": "Standard Selling", "taxes_and_charges": _taxes("Quotation", company),
			"items": [{"item_code": _code(c), "qty": rng.randint(5, 25), "rate": RATES[c][1]} for c in rng.sample(furniture, 3)],
		})
		if q.taxes_and_charges:
			q.set_taxes()
		q.insert(ignore_permissions=True)
		q.submit()
	log(f"{n_si} sales invoices, {n_pi} purchase invoices, 4 sales orders, 3 quotations")


# ---------------------------------------------------------------- people
def leave_and_attendance(company, rng, days=30):
	today = getdate(nowdate())
	hl = frappe.db.get_value("Company", company, "default_holiday_list")
	holidays = {getdate(d) for d in frappe.get_all("Holiday", filters={"parent": hl}, pluck="holiday_date")}
	emps = frappe.get_all("Employee", filters={"company": company, "status": "Active"},
		fields=["name", "date_of_joining"], order_by="name")
	types = [t for t in ("Casual Leave", "Sick Leave", "Privilege Leave") if frappe.db.exists("Leave Type", t)]

	def leave(emp, start, end, status, reason):
		la = frappe.get_doc({
			"doctype": "Leave Application", "employee": emp, "leave_type": rng.choice(types),
			"from_date": start, "to_date": end, "company": company, "status": status,
			"description": reason, "posting_date": min(getdate(start), today),
		})
		la.insert(ignore_permissions=True)
		if status == "Approved":
			la.submit()  # marks attendance as On Leave for those days
		return la

	reasons = ["Family function", "Not feeling well", "Personal work", "Travel", "Medical appointment"]
	if types:
		# past approved leave, two people on leave today, and open requests ahead
		for e in rng.sample(emps, 8):
			start = add_days(today, -rng.randint(3, days - 2))
			if start in holidays:
				continue
			try:
				leave(e.name, start, add_days(start, rng.randint(0, 1)), "Approved", rng.choice(reasons))
			except frappe.ValidationError:
				frappe.db.rollback()
		for e in rng.sample(emps, 2):
			try:
				leave(e.name, today, add_days(today, 1), "Approved", rng.choice(reasons))
			except frappe.ValidationError:
				frappe.db.rollback()
		for e in rng.sample(emps, 5):
			start = add_days(today, rng.randint(3, 20))
			try:
				leave(e.name, start, add_days(start, rng.randint(0, 3)), "Open", rng.choice(reasons))
			except frappe.ValidationError:
				frappe.db.rollback()
		frappe.db.commit()

	marked = set(
		(r.employee, getdate(r.attendance_date))
		for r in frappe.get_all("Attendance", filters={"company": company, "docstatus": ["<", 2],
			"attendance_date": [">=", add_days(today, -days)]}, fields=["employee", "attendance_date"])
	)
	n = 0
	for d in _working_days(add_days(today, -days), today, holidays):
		for e in emps:
			if getdate(e.date_of_joining) > d or (e.name, d) in marked:
				continue
			r = rng.random()
			status = "Present" if r < 0.86 else "Work From Home" if r < 0.93 else "Half Day" if r < 0.96 else "Absent"
			att = frappe.get_doc({
				"doctype": "Attendance", "employee": e.name, "attendance_date": d, "company": company, "status": status,
			})
			if status == "Half Day" and types:
				att.leave_type = types[0]
			att.insert(ignore_permissions=True)
			att.submit()
			n += 1
		frappe.db.commit()  # one day at a time
	log(f"{n} attendance records")


def expense_claims(company, rng):
	if not frappe.db.exists("DocType", "Expense Claim"):
		return
	claim_type = frappe.db.get_value("Expense Claim Type", "Travel") or frappe.db.get_value("Expense Claim Type", {})
	if not claim_type:
		return
	ect = frappe.get_doc("Expense Claim Type", claim_type)
	if not any(a.company == company for a in ect.accounts):
		account = frappe.db.get_value("Account", {"company": company, "account_name": "Travel Expenses", "is_group": 0}) or \
			frappe.db.get_value("Account", {"company": company, "root_type": "Expense", "is_group": 0})
		ect.append("accounts", {"company": company, "default_account": account})
		ect.save(ignore_permissions=True)
	account = frappe.db.get_value("Company", company, "default_payable_account")
	emps = frappe.get_all("Employee", filters={"company": company, "status": "Active"}, pluck="name")
	today = getdate(nowdate())
	for i, e in enumerate(rng.sample(emps, 5)):
		frappe.get_doc({
			"doctype": "Expense Claim", "employee": e, "company": company, "posting_date": add_days(today, -i * 2),
			"payable_account": account, "approval_status": "Draft",
			"expenses": [{"expense_date": add_days(today, -i * 2 - 1), "expense_type": claim_type,
				"amount": rng.choice([450, 1200, 2350, 780, 3100]), "sanctioned_amount": 0,
				"description": rng.choice(["Client visit taxi", "Team lunch", "Courier charges", "Hotel stay", "Site visit fuel"])}],
		}).insert(ignore_permissions=True)
	log("5 expense claims")


# ---------------------------------------------------------------- run
def run(seed=None):
	frappe.flags.mute_emails = True
	frappe.set_user("Administrator")
	company = _company()
	if not company:
		frappe.throw("Run rnd_demo.demo_data.base first.")
	rng = random.Random(seed if seed is not None else getdate(nowdate()).toordinal())
	sales_and_purchases(company, rng)
	leave_and_attendance(company, rng)
	expense_claims(company, rng)
	frappe.db.commit()
	log("transactions done")
