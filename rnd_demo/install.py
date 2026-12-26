"""White-label settings, applied on install and after every migrate.

rndstore_erp already sets the app name, logo and favicon. This adds what a
public demo needs so visitors see only "R&D store.in ERP": no onboarding
tours, no "Powered by" footer text, no standard email footer, no sign-up.
Visible labels such as "ERPNext Settings" are renamed through
rnd_demo/translations/en.csv.
"""

import frappe

SETTINGS = {
	"System Settings": {
		"enable_onboarding": 0,
		"disable_standard_email_footer": 1,
	},
	"Website Settings": {
		"footer_powered": "R&D store.in ERP",
		"disable_signup": 1,
		"hide_footer_signup": 1,
	},
}


def apply_white_label():
	for doctype, values in SETTINGS.items():
		meta = frappe.get_meta(doctype)
		for field, value in values.items():
			if meta.has_field(field):
				frappe.db.set_single_value(doctype, field, value)
	frappe.clear_cache()


def after_install():
	apply_white_label()


def after_migrate():
	apply_white_label()
