// Login page in demo mode: a card with the demo login and a one-click
// "Try the demo" button. Shows nothing when the site is not a demo.
(function () {
	"use strict";

	const esc = (s) =>
		String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

	async function startDemo(btn) {
		btn.disabled = true;
		btn.textContent = "Opening the demo…";
		try {
			const r = await fetch("/api/method/rnd_demo.demo.start_demo", {
				method: "POST",
				headers: { Accept: "application/json" },
				credentials: "same-origin",
			});
			const data = await r.json();
			if (!r.ok) throw new Error((data && data._server_messages) || r.statusText);
			window.location.href = (data.message && data.message.home_page) || "/app";
		} catch (e) {
			btn.disabled = false;
			btn.textContent = "Try the demo";
			alert("The demo could not be opened. Please sign in with the details shown.");
		}
	}

	function fillForm(info) {
		const email = document.querySelector("#login_email");
		const pass = document.querySelector("#login_password");
		if (email) email.value = info.user;
		if (pass) pass.value = info.password;
		if (email) email.dispatchEvent(new Event("input", { bubbles: true }));
	}

	async function mount() {
		if (!document.body || document.body.getAttribute("data-path") !== "login") return;
		const section = document.querySelector("#page-login section.for-login");
		if (!section || document.querySelector(".rnd-demo-card")) return;

		let info = {};
		try {
			const r = await fetch("/api/method/rnd_demo.demo.login_info", { credentials: "same-origin" });
			info = (await r.json()).message || {};
		} catch (e) {
			return;
		}
		if (!info.user) return;

		const card = document.createElement("div");
		card.className = "rnd-demo-card";
		card.innerHTML = `
			<div class="rnd-demo-card-head">
				<span class="rnd-demo-badge">Demo</span>
				<span>Explore with sample data. It resets every day at ${esc(info.reset_time)}.</span>
			</div>
			<dl class="rnd-demo-creds">
				<div><dt>Email</dt><dd>${esc(info.user)}</dd></div>
				${info.password ? `<div><dt>Password</dt><dd>${esc(info.password)}</dd></div>` : ""}
			</dl>
			<div class="rnd-demo-actions">
				<button type="button" class="rnd-demo-go">Try the demo</button>
				${info.password ? `<button type="button" class="rnd-demo-fill">Fill in the form</button>` : ""}
			</div>`;
		section.appendChild(card);
		card.querySelector(".rnd-demo-go").addEventListener("click", (e) => startDemo(e.currentTarget));
		const fill = card.querySelector(".rnd-demo-fill");
		if (fill) fill.addEventListener("click", () => fillForm(info));
	}

	if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", mount);
	else mount();
})();
