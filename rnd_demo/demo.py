"""Demo mode.

Demo mode is on when the site config has an "rnd_demo" block, which
scripts/install.sh writes:

    "rnd_demo": {"user": "demo@rndstore.in", "password": "...", "reset_time": "03:00"}

The demo user's password is meant to be public (it is printed on the login
page). The Administrator password is never shown anywhere.
"""

import frappe
from frappe import _
from frappe.rate_limiter import rate_limit


def settings() -> dict:
	conf = frappe.conf.get("rnd_demo")
	return conf if isinstance(conf, dict) else {}


def demo_user() -> str | None:
	return settings().get("user")


def is_demo() -> bool:
	user = demo_user()
	return bool(user) and bool(frappe.db.exists("User", {"name": user, "enabled": 1}))


# ---------------------------------------------------------------- login page
@frappe.whitelist(allow_guest=True)
def login_info() -> dict:
	"""What the login page shows. Empty when demo mode is off."""
	if not is_demo():
		return {}
	conf = settings()
	return {
		"user": conf.get("user"),
		"password": conf.get("password") or "",
		"reset_time": conf.get("reset_time") or "03:00",
	}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=20, seconds=60)
def start_demo() -> dict:
	"""One-click 'Try the demo': signs the visitor in as the demo user."""
	if not is_demo():
		frappe.throw(_("The demo is not available."), frappe.PermissionError)
	frappe.local.login_manager.login_as(demo_user())
	return {"home_page": "/app/rnd-apps"}


# ---------------------------------------------------------------- desk
def boot_session(bootinfo):
	if is_demo():
		bootinfo.rnd_demo = {
			"is_demo_user": frappe.session.user == demo_user(),
			"reset_time": settings().get("reset_time") or "03:00",
		}


# ---------------------------------------------------------------- guard
def _is_demo_session() -> bool:
	return bool(demo_user()) and frappe.session.user == demo_user()


def guard_demo_user(doc, method=None):
	"""The shared demo user may not change its own login details."""
	if not _is_demo_session() or doc.name != demo_user():
		return
	if doc.get("new_password"):
		frappe.throw(_("The password of the demo user cannot be changed."))
	before = doc.get_doc_before_save()
	if before and (before.email != doc.email or before.enabled != doc.enabled):
		frappe.throw(_("The demo user's email and status cannot be changed."))


@frappe.whitelist(allow_guest=True)
def update_password(*args, **kwargs):
	if _is_demo_session():
		frappe.throw(_("The password of the demo user cannot be changed."))
	from frappe.core.doctype.user.user import update_password as core_update_password

	return core_update_password(*args, **kwargs)
