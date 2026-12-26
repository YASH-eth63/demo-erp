// Desk side of the demo: glass icons for the launcher, the demo banner and a
// branded About box (Frappe's lists the framework and app names).
import { glassIcon } from "./glass_icons";
import { watchLauncher } from "./launcher_glass";

window.rnd_glass_icon = glassIcon; // used by the HR dashboard page

function mountBanner() {
	const info = frappe.boot && frappe.boot.rnd_demo;
	if (!info || document.getElementById("rnd-demo-banner")) return;
	if (sessionStorage.getItem("rnd_demo_banner_hidden")) return;
	const el = document.createElement("div");
	el.id = "rnd-demo-banner";
	el.setAttribute("role", "status");
	el.innerHTML = `<span class="rnd-demo-dot" aria-hidden="true"></span>
		<span><b>${__("Demo")}</b> · ${__("Sample data, reset every day at {0}", [frappe.utils.escape_html(info.reset_time)])}</span>`;
	el.title = __("Click to hide");
	el.addEventListener("click", () => {
		sessionStorage.setItem("rnd_demo_banner_hidden", "1");
		el.remove();
	});
	document.body.appendChild(el);
}

function brandedAbout() {
	const d = new frappe.ui.Dialog({ title: __("About") });
	d.$body.html(`<div class="rnd-about">
		<img src="/assets/rndstore_erp/images/rnd-logo.png" alt="R&amp;D store.in">
		<h4>R&amp;D store.in ERP</h4>
		<p>${__("Sales, purchase, stock, accounts and people in one system.")}</p>
		<p class="text-muted small">${__("This is a demo. Data is sample data and is reset every day.")}</p>
	</div>`);
	d.show();
}

$(document).on("app_ready", () => {
	mountBanner();
	watchLauncher();
	if (frappe.ui.misc) frappe.ui.misc.about = brandedAbout;
});
