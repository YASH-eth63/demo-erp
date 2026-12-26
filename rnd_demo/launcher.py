"""Launcher additions for the demo, without changing rndstore_erp.

rndstore_erp's launcher (/app/rnd-apps) asks rndstore_erp.launcher.launcher_items
for its tiles. hooks.override_whitelisted_methods points that call here: we
take rndstore_erp's answer as it is and add the tiles listed in the
`rnd_launcher_extra` hook (the HR Dashboard). Glass icons are drawn in the
browser (public/js/launcher_glass.js).
"""

import frappe
from frappe import _


@frappe.whitelist()
def launcher_items():
	from rndstore_erp.launcher import launcher_items as rndstore_launcher_items

	data = rndstore_launcher_items()
	roles = set(frappe.get_roles())
	is_admin = frappe.session.user == "Administrator" or "System Manager" in roles
	have = {d.get("route") for d in data.get("departments", [])}

	for extra in frappe.get_hooks("rnd_launcher_extra") or []:
		allowed = set(extra.get("roles") or [])
		if allowed and not (is_admin or allowed & roles):
			continue
		if extra.get("route") in have:
			continue
		data.setdefault("departments", []).append({
			"name": extra.get("name"),
			"label": _(extra.get("label") or extra.get("name")),
			"route": extra.get("route"),
			"icon": extra.get("name"),
			"icon_key": extra.get("icon_key"),
			"family": extra.get("family") or "navy",
		})
	return data
