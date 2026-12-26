"""rnd_demo: the public demo of the R&D store.in ERP.

Install it only on the demo site, never on production. It sits on top of
rndstore_erp (brand, theme, launcher) and adds:

* demo mode: demo login card and one-click "Try the demo" on the login page,
  a demo banner in Desk, a demo user who cannot change its password
* white label: visitors never see the names ERPNext or Frappe
* glass icons on the app launcher and an HR dashboard (/app/rnd-hr)
* a public HR front page at / and sample data (rnd_demo.demo_data)
"""

app_name = "rnd_demo"
app_title = "R&D store.in ERP Demo"
app_publisher = "R&D store.in"
app_description = "Public demo: demo login, white label, glass icons, HR dashboard, sample data"
app_license = "Proprietary"

required_apps = ["erpnext", "hrms", "rndstore_erp"]

# ---------------------------------------------------------------- assets
app_include_css = "rnd_demo_desk.bundle.css"
app_include_js = "rnd_demo_desk.bundle.js"
web_include_css = "rnd_demo_web.bundle.css"
web_include_js = "rnd_demo_web.bundle.js"

# ---------------------------------------------------------------- website
home_page = "rnd-home"  # public HR front page (www/rnd-home.html)
website_redirects = [
	# Frappe's own app chooser lists the products by their original names.
	{"source": r"/apps/?", "target": "/app/rnd-apps"},
]

# ---------------------------------------------------------------- desk
boot_session = "rnd_demo.demo.boot_session"

# Tiles added to rndstore_erp's launcher by rnd_demo.launcher (rndstore_erp
# itself is not changed; see override_whitelisted_methods below).
rnd_launcher_extra = [
	{
		"name": "HR Dashboard",
		"label": "HR Dashboard",
		"route": "/app/rnd-hr",
		"icon_key": "hrdash",
		"family": "emerald",
		"description": "People, attendance and leave at a glance",
		"roles": ["HR User", "HR Manager"],
	},
]

# ---------------------------------------------------------------- demo user guard
doc_events = {
	# before_validate: User.validate itself moves new_password aside and blanks it.
	"User": {"before_validate": "rnd_demo.demo.guard_demo_user"},
}
override_whitelisted_methods = {
	# rndstore_erp's launcher tiles plus the demo's own (HR Dashboard).
	"rndstore_erp.launcher.launcher_items": "rnd_demo.launcher.launcher_items",
	# The change-password call writes the password directly, without the
	# User validate hook, so it is wrapped as well.
	"frappe.core.doctype.user.user.update_password": "rnd_demo.demo.update_password",
}

# ---------------------------------------------------------------- install
after_install = "rnd_demo.install.after_install"
after_migrate = "rnd_demo.install.after_migrate"
