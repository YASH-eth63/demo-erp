"""Base of the demo: company, masters, people, demo user.

Run once by scripts/install.sh, before the golden snapshot. Everything that
depends on today's date (invoices, attendance, leave) is in transactions.py,
which the nightly reset runs again so the demo always looks current.

Each step skips records that already exist, so a rerun is safe.
"""

import frappe
from frappe.utils import add_days, add_years, getdate, nowdate

from rnd_demo.demo_data import catalogue as C


def log(msg):
	print(f"[rnd_demo] {msg}", flush=True)


# ---------------------------------------------------------------- company
def fiscal_year_bounds(today=None):
	today = getdate(today or nowdate())
	start_year = today.year if today.month >= 4 else today.year - 1
	return f"{start_year}-04-01", f"{start_year + 1}-03-31"


def complete_setup(company, abbr):
	if frappe.is_setup_complete():
		log("setup already complete")
		return
	from frappe.desk.page.setup_wizard.setup_wizard import setup_complete

	fy_start, fy_end = fiscal_year_bounds()
	result = setup_complete({
		"language": "English",
		"country": "India",
		"timezone": "Asia/Kolkata",
		"currency": "INR",
		"company_name": company,
		"company_abbr": abbr,
		"company_tagline": "Electronics, automation and office furniture",
		"industry": "Distribution",
		"chart_of_accounts": "Standard",
		"fy_start_date": fy_start,
		"fy_end_date": fy_end,
		"setup_demo": 0,
		# no "email": the wizard would make a second System Manager
	})
	if not frappe.is_setup_complete():
		frappe.throw(f"Setup wizard did not finish: {result}")
	log(f"setup complete: {company} ({abbr})")


def previous_fiscal_year():
	"""Sales history reaches back six months; in April-September that is last year."""
	start, end = fiscal_year_bounds()
	prev_start, prev_end = str(add_years(start, -1)), str(add_years(end, -1))
	name = f"{prev_start[:4]}-{prev_end[:4]}"
	if not frappe.db.exists("Fiscal Year", {"year_start_date": prev_start}):
		fy = frappe.get_doc({"doctype": "Fiscal Year", "year": name, "year_start_date": prev_start, "year_end_date": prev_end})
		fy.insert(ignore_permissions=True)
		log(f"fiscal year {name}")


# ---------------------------------------------------------------- settings
def settings():
	hr = frappe.get_single("HR Settings")
	for field, value in {
		"leave_approver_mandatory_in_leave_application": 0,
		"expense_approver_mandatory_in_expense_claim": 0,
		"send_birthday_reminders": 0,
		"send_work_anniversary_reminders": 0,
		"send_holiday_reminders": 0,
		"send_leave_notification": 0,
	}.items():
		if hr.meta.has_field(field):
			hr.set(field, value)
	hr.save(ignore_permissions=True)

	stock = frappe.get_single("Stock Settings")
	stock.allow_negative_stock = 1  # demo visitors can sell without first buying
	stock.save(ignore_permissions=True)

	selling = frappe.get_single("Selling Settings")
	selling.so_required = "No"
	selling.dn_required = "No"
	selling.save(ignore_permissions=True)

	buying = frappe.get_single("Buying Settings")
	buying.po_required = "No"
	buying.pr_required = "No"
	buying.save(ignore_permissions=True)


# ---------------------------------------------------------------- masters
def item_groups():
	root = frappe.db.get_value("Item Group", {"is_group": 1, "parent_item_group": ["in", ["", None]]}) or "All Item Groups"
	for name in C.ITEM_GROUPS:
		if not frappe.db.exists("Item Group", name):
			frappe.get_doc({"doctype": "Item Group", "item_group_name": name, "parent_item_group": root}).insert(ignore_permissions=True)


def hsn(code, description):
	if frappe.db.exists("DocType", "GST HSN Code") and not frappe.db.exists("GST HSN Code", code):
		frappe.get_doc({"doctype": "GST HSN Code", "hsn_code": code, "description": description}).insert(ignore_permissions=True)


def items(company):
	price_buy = "Standard Buying"
	price_sell = "Standard Selling"
	has_hsn = frappe.get_meta("Item").has_field("gst_hsn_code")
	tax_18 = frappe.db.get_value("Item Tax Template", {"company": company, "gst_rate": 18}) if frappe.get_meta(
		"Item Tax Template").has_field("gst_rate") else None
	for code, name, group, hsn_code, buy, sell, _qty, desc in C.ITEMS:
		item_code = code.upper().replace("_", "-")
		if not frappe.db.exists("Item", item_code):
			doc = frappe.get_doc({
				"doctype": "Item",
				"item_code": item_code,
				"item_name": name,
				"item_group": group,
				"stock_uom": "Nos",
				"is_stock_item": 1,
				"include_item_in_manufacturing": 0,
				"description": desc,
				"image": C.IMG.format(code),
				"valuation_rate": buy,
				"standard_rate": sell,
				"opening_stock": 0,
			})
			if has_hsn:
				hsn(hsn_code, group)
				doc.gst_hsn_code = hsn_code
			if tax_18:
				doc.append("taxes", {"item_tax_template": tax_18})
			doc.insert(ignore_permissions=True)
		for price_list, rate in ((price_buy, buy), (price_sell, sell)):
			if not frappe.db.exists("Item Price", {"item_code": item_code, "price_list": price_list}):
				frappe.get_doc({"doctype": "Item Price", "item_code": item_code, "price_list": price_list,
					"price_list_rate": rate}).insert(ignore_permissions=True)
	log(f"{len(C.ITEMS)} items")


def parties():
	cust_group = frappe.db.get_value("Customer Group", {"is_group": 0}) or "Commercial"
	territory = "India" if frappe.db.exists("Territory", "India") else frappe.db.get_value("Territory", {"is_group": 0})
	for name, group in C.CUSTOMERS:
		if not frappe.db.exists("Customer", name):
			frappe.get_doc({
				"doctype": "Customer", "customer_name": name, "customer_type": "Company",
				"customer_group": group if frappe.db.exists("Customer Group", group) else cust_group,
				"territory": territory,
			}).insert(ignore_permissions=True)
	sup_group = frappe.db.get_value("Supplier Group", {"is_group": 0})
	for name, group in C.SUPPLIERS:
		if not frappe.db.exists("Supplier", name):
			if not frappe.db.exists("Supplier Group", group):
				frappe.get_doc({"doctype": "Supplier Group", "supplier_group_name": group,
					"parent_supplier_group": "All Supplier Groups"}).insert(ignore_permissions=True)
			frappe.get_doc({"doctype": "Supplier", "supplier_name": name, "supplier_type": "Company",
				"supplier_group": group or sup_group}).insert(ignore_permissions=True)
	log(f"{len(C.CUSTOMERS)} customers, {len(C.SUPPLIERS)} suppliers")


def opening_stock(company):
	if frappe.db.exists("Stock Reconciliation", {"company": company, "purpose": "Opening Stock", "docstatus": 1}):
		return
	warehouse = frappe.db.get_value("Warehouse", {"company": company, "is_group": 0, "warehouse_name": "Stores"}) or \
		frappe.db.get_value("Warehouse", {"company": company, "is_group": 0})
	start, _end = fiscal_year_bounds()
	sr = frappe.get_doc({
		"doctype": "Stock Reconciliation",
		"company": company,
		"purpose": "Opening Stock",
		"posting_date": str(add_years(start, -1)),  # before any sales history
		"set_posting_time": 1,
		"expense_account": frappe.db.get_value("Account", {"company": company, "account_name": "Temporary Opening"}),
		"items": [
			{"item_code": code.upper().replace("_", "-"), "warehouse": warehouse, "qty": qty * 3, "valuation_rate": buy}
			for code, _n, _g, _h, buy, _s, qty, _d in C.ITEMS
		],
	})
	sr.insert(ignore_permissions=True)
	sr.submit()
	log("opening stock")


def bank_account(company):
	"""Payments in the demo go through a current account, not cash."""
	abbr = frappe.db.get_value("Company", company, "abbr")
	name = f"Current Account - {abbr}"
	if not frappe.db.exists("Account", name):
		parent = frappe.db.get_value("Account", {"company": company, "account_type": "Bank", "is_group": 1})
		frappe.get_doc({"doctype": "Account", "account_name": "Current Account", "company": company,
			"parent_account": parent, "account_type": "Bank", "is_group": 0}).insert(ignore_permissions=True)
	frappe.db.set_value("Company", company, "default_bank_account", name)


# ---------------------------------------------------------------- people
def holiday_list(company):
	year = getdate(nowdate()).year
	name = f"{company} {year}"
	if not frappe.db.exists("Holiday List", name):
		hl = frappe.get_doc({
			"doctype": "Holiday List", "holiday_list_name": name,
			"from_date": f"{year}-01-01", "to_date": f"{year + 1}-12-31", "weekly_off": "Sunday",
		})
		hl.get_weekly_off_dates()
		for y in (year, year + 1):
			for month, day, desc in C.HOLIDAYS:
				date = getdate(f"{y}-{month:02d}-{day:02d}")
				if not any(getdate(h.holiday_date) == date for h in hl.holidays):
					hl.append("holidays", {"holiday_date": date, "description": desc})
		hl.insert(ignore_permissions=True)
	frappe.db.set_value("Company", company, "default_holiday_list", name)
	return name


def department(name, company):
	full = frappe.db.get_value("Department", {"department_name": name, "company": company})
	if full:
		return full
	root = frappe.db.get_value("Department", {"is_group": 1, "parent_department": ["in", ["", None]]}) or "All Departments"
	doc = frappe.get_doc({"doctype": "Department", "department_name": name, "company": company, "parent_department": root})
	doc.insert(ignore_permissions=True)
	return doc.name


def designation(name):
	if not frappe.db.exists("Designation", name):
		frappe.get_doc({"doctype": "Designation", "designation_name": name}).insert(ignore_permissions=True)
	return name


def employees(company):
	"""32 people. Birthdays and joining days are spread so the dashboard
	always has a few celebrations and a couple of new joiners."""
	today = getdate(nowdate())
	made = 0
	for i, (first, last, dept, desig) in enumerate(C.EMPLOYEES, start=1):
		if frappe.db.exists("Employee", {"first_name": first, "last_name": last, "company": company}):
			continue
		female = i % 2 == 0
		# birthday: every ~11 days through the year, so 2-3 fall in any month
		dob = add_years(add_days(today, (i * 11) % 365 - 20), -(24 + (i * 7) % 20))
		# joining: most 1-8 years ago, two joined this month
		if i in (31, 32):
			doj = add_days(today.replace(day=1), i - 31)
		else:
			doj = add_years(add_days(today, (i * 23) % 360 - 180), -(1 + i % 8))
		frappe.get_doc({
			"doctype": "Employee",
			"first_name": first,
			"last_name": last,
			"gender": "Female" if female else "Male",
			"date_of_birth": dob,
			"date_of_joining": doj,
			"company": company,
			"department": department(dept, company),
			"designation": designation(desig),
			"status": "Active",
			"image": C.AVATAR.format(i),
			"company_email": f"{first.lower()}.{last.lower()}@demo.rndstore.in",
			"cell_number": f"+91 98{(i * 7919) % 100000000:08d}",
		}).insert(ignore_permissions=True)
		made += 1
	md = frappe.db.get_value("Employee", {"first_name": "Rohan", "last_name": "Mehta", "company": company})
	if md:
		frappe.db.sql("update `tabEmployee` set reports_to=%s where company=%s and name!=%s and ifnull(reports_to,'')=''",
			(md, company, md))
	log(f"{made} employees")


def leave_allocations(company):
	start, end = fiscal_year_bounds()
	types = [t for t in ("Casual Leave", "Sick Leave", "Privilege Leave") if frappe.db.exists("Leave Type", t)]
	days = {"Casual Leave": 12, "Sick Leave": 8, "Privilege Leave": 18}
	for emp in frappe.get_all("Employee", filters={"company": company, "status": "Active"}, pluck="name"):
		for lt in types:
			if frappe.db.exists("Leave Allocation", {"employee": emp, "leave_type": lt, "to_date": end, "docstatus": 1}):
				continue
			doj = frappe.db.get_value("Employee", emp, "date_of_joining")
			la = frappe.get_doc({
				"doctype": "Leave Allocation", "employee": emp, "leave_type": lt,
				"from_date": max(getdate(start), getdate(doj)), "to_date": end, "new_leaves_allocated": days[lt],
			})
			la.insert(ignore_permissions=True)
			la.submit()
	log("leave allocations")


def recruitment(company):
	if not frappe.db.exists("DocType", "Job Opening"):
		return
	for title, dept, n in C.JOBS:
		if frappe.db.exists("Job Opening", {"job_title": title}):
			continue
		frappe.get_doc({
			"doctype": "Job Opening", "job_title": title, "designation": designation(title),
			"department": department(dept, company), "company": company, "status": "Open",
			"planned_vacancies": n, "description": f"We are hiring a {title} for our {dept} team.",
		}).insert(ignore_permissions=True)
	for name, job in C.APPLICANTS:
		if frappe.db.exists("Job Applicant", {"applicant_name": name}):
			continue
		opening = frappe.db.get_value("Job Opening", {"job_title": job})
		slug = name.lower().replace(" ", ".")
		frappe.get_doc({
			"doctype": "Job Applicant", "applicant_name": name, "email_id": f"{slug}@applicant.demo.rndstore.in",
			"job_title": opening, "status": "Open",
		}).insert(ignore_permissions=True)
	log("job openings and applicants")


# ---------------------------------------------------------------- demo user
def demo_user(company):
	from rnd_demo.demo import settings as demo_settings

	conf = demo_settings()
	email = conf.get("user")
	if not email:
		log("no rnd_demo.user in site config: demo user skipped")
		return
	if frappe.db.exists("User", email):
		user = frappe.get_doc("User", email)
	else:
		user = frappe.get_doc({
			"doctype": "User", "email": email, "first_name": "Demo", "last_name": "Visitor",
			"user_type": "System User", "send_welcome_email": 0,
		})
		user.flags.no_welcome_mail = True
		user.insert(ignore_permissions=True)
	have = {r.role for r in user.roles}
	for role in C.DEMO_ROLES:
		if role not in have and frappe.db.exists("Role", role):
			user.append("roles", {"role": role})
	user.enabled = 1
	user.save(ignore_permissions=True)
	if conf.get("password"):
		from frappe.utils.password import update_password

		update_password(email, conf["password"])
	frappe.defaults.set_user_default("Company", company, email)
	log(f"demo user {email} with {len(user.roles)} roles")


# ---------------------------------------------------------------- run
def run(company, abbr):
	frappe.flags.mute_emails = True
	frappe.set_user("Administrator")
	complete_setup(company, abbr)
	frappe.db.commit()
	company = frappe.db.get_value("Company", {"company_name": company}) or company
	previous_fiscal_year()
	settings()
	item_groups()
	items(company)
	parties()
	bank_account(company)
	opening_stock(company)
	frappe.db.commit()
	holiday_list(company)
	employees(company)
	leave_allocations(company)
	recruitment(company)
	demo_user(company)
	frappe.db.set_default("rnd_demo_company", company)
	frappe.db.commit()
	log("base done")
