// Front page (/): glass icons, mobile menu, one-click demo.
import { glassIcon } from "./glass_icons";

function icons() {
	document.querySelectorAll("[data-glass]").forEach((el) => {
		el.innerHTML = glassIcon(el.getAttribute("data-glass"));
	});
}

function menu() {
	const btn = document.querySelector(".rl-burger");
	const nav = document.querySelector(".rl-menu");
	if (!btn || !nav) return;
	btn.addEventListener("click", () => {
		const open = btn.getAttribute("aria-expanded") !== "true";
		btn.setAttribute("aria-expanded", String(open));
		nav.classList.toggle("is-open", open);
	});
	nav.addEventListener("click", (e) => {
		if (e.target.closest("a")) {
			btn.setAttribute("aria-expanded", "false");
			nav.classList.remove("is-open");
		}
	});
}

async function tryDemo(btn) {
	const label = btn.textContent;
	btn.disabled = true;
	btn.textContent = "Opening…";
	try {
		const r = await fetch("/api/method/rnd_demo.demo.start_demo", {
			method: "POST",
			headers: { Accept: "application/json" },
			credentials: "same-origin",
		});
		const data = await r.json();
		if (!r.ok) throw new Error(r.statusText);
		window.location.href = (data.message && data.message.home_page) || "/app";
	} catch (e) {
		btn.disabled = false;
		btn.textContent = label;
		window.location.href = "/login";
	}
}

function demoButtons() {
	document.querySelectorAll(".rl-try").forEach((b) => b.addEventListener("click", () => tryDemo(b)));
}

function navShadow() {
	const nav = document.querySelector(".rl-nav");
	if (!nav) return;
	const on = () => nav.classList.toggle("is-scrolled", window.scrollY > 8);
	on();
	window.addEventListener("scroll", on, { passive: true });
}

function init() {
	icons();
	menu();
	demoButtons();
	navShadow();
}

if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
else init();
