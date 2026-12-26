// Glass icons on rndstore_erp's launcher (/app/rnd-apps), without changing
// rndstore_erp: once the launcher has drawn its tiles, each tile's icon is
// swapped for the glass version. Tiles are matched by their route.
import { glassIcon } from "./glass_icons";

// Workspace or page name -> glyph key (same keys as rndstore_erp's launcher).
const KEY_BY_NAME = {
	"Company Overview": "overview", "Executive Desk": "executive", "Sales Desk": "sales", "Store Desk": "store",
	"Warehouse Desk": "stock", "Purchase Desk": "buying", "Accounts Desk": "accounts", "HR Desk": "hr",
	"Payroll Desk": "payroll", "Production Desk": "production", "Software Projects Desk": "projects",
	"Service Desk": "service", Accounting: "accounts", Payables: "expense", Receivables: "accounts",
	"Financial Reports": "reports", Assets: "assets", Selling: "sales", CRM: "crm", Buying: "buying",
	Stock: "stock", Manufacturing: "production", Quality: "quality", Projects: "projects", Support: "service",
	HR: "hr", Recruitment: "recruitment", "Employee Lifecycle": "hr", Performance: "performance",
	"Shift & Attendance": "attendance", Leaves: "leaves", "Expense Claims": "expense", Payroll: "payroll",
	"Salary Payout": "payroll", "Tax & Benefits": "reports", Users: "users", Website: "website", Tools: "tools",
	"ERPNext Settings": "settings", "ERPNext Integrations": "integrations", Integrations: "integrations",
	Build: "build", Home: "home",
};

// Extra pages that are not workspaces.
const KEY_BY_ROUTE = {
	"/app/rnd-dashboard": "overview",
	"/app/rnd-hr": "hrdash",
};
const DESC_BY_ROUTE = {
	"/app/rnd-hr": __("People, attendance and leave at a glance"),
};

// Same rule as rndstore_erp.launcher._route (frappe.scrub, then "_" -> "-").
const routeOf = (name) => "/app/" + name.replace(/[ -]/g, "_").toLowerCase().replace(/_/g, "-");

const KEY = { ...KEY_BY_ROUTE };
for (const [name, key] of Object.entries(KEY_BY_NAME)) KEY[routeOf(name)] = key;

function decode(route) {
	try {
		return decodeURI(route || "");
	} catch (e) {
		return route || "";
	}
}

function glassify(root) {
	root.querySelectorAll(".rnd-tile:not([data-rnd-glass])").forEach((tile) => {
		tile.setAttribute("data-rnd-glass", "1");
		const route = decode(tile.getAttribute("data-route"));
		const icon = tile.querySelector(".rnd-tile-icon");
		if (!icon) return;
		icon.innerHTML = glassIcon(KEY[route] || "app");
		icon.classList.add("rnd-tile-icon-glass");
		const desc = DESC_BY_ROUTE[route];
		if (desc && tile.classList.contains("rnd-tile-big") && !tile.querySelector(".rnd-tile-desc")) {
			const text = tile.querySelector(".rnd-tile-text");
			if (text) text.insertAdjacentHTML("beforeend", `<span class="rnd-tile-desc">${frappe.utils.escape_html(desc)}</span>`);
		}
	});
}

export function watchLauncher() {
	let queued = false;
	const run = () => {
		queued = false;
		glassify(document);
	};
	new MutationObserver(() => {
		if (!queued) {
			queued = true;
			requestAnimationFrame(run);
		}
	}).observe(document.body, { childList: true, subtree: true });
	run();
}
