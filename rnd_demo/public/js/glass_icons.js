// Glass icons: a coloured shape behind a frosted pane, with the line glyph on
// the pane. Every icon uses the same 48-unit canvas, pane and stroke, so the
// set reads as one family; only the colour changes with the meaning.
import { GLYPHS } from "./glyphs";

const HUES = {
	blue: ["#5b93ff", "#2447d0"],
	violet: ["#b07bff", "#5a32d4"],
	teal: ["#37dcc6", "#0c8a84"],
	green: ["#5fe39a", "#139a55"],
	amber: ["#ffcf66", "#ee7d1f"],
	rose: ["#ff86ab", "#dc3567"],
	cyan: ["#62d6ff", "#1a74db"],
	indigo: ["#8796ff", "#3436c9"],
	gold: ["#f3dca6", "#bf933f"],
	slate: ["#aebdd3", "#56667f"],
};

const KEY_HUE = {
	sales: "blue", store: "amber", stock: "cyan", buying: "violet", accounts: "green",
	hr: "rose", payroll: "gold", production: "indigo", projects: "violet", service: "teal",
	executive: "gold", overview: "blue", crm: "rose", quality: "green", assets: "amber",
	users: "slate", website: "cyan", tools: "slate", settings: "slate", integrations: "indigo",
	build: "slate", leaves: "teal", expense: "amber", attendance: "cyan", reports: "indigo",
	recruitment: "rose", performance: "green", home: "blue", app: "slate", hrdash: "rose",
};

let seq = 0;

export function glassIcon(key) {
	const glyph = GLYPHS[key] || GLYPHS.app;
	const [c1, c2] = HUES[KEY_HUE[key] || "slate"];
	const n = `rgi${++seq}`;
	return `<svg viewBox="0 0 48 48" aria-hidden="true" focusable="false" class="rnd-glass-ico">
<defs>
	<linearGradient id="${n}g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${c1}"/><stop offset="1" stop-color="${c2}"/></linearGradient>
	<linearGradient id="${n}p" x1="0" y1="0" x2="0.4" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".78"/><stop offset="1" stop-color="#fff" stop-opacity=".42"/></linearGradient>
	<filter id="${n}b" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="2.6"/></filter>
	<filter id="${n}s" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="2.2"/></filter>
	<clipPath id="${n}c"><rect x="5" y="11" width="33" height="32" rx="9.5"/></clipPath>
</defs>
<circle cx="31.5" cy="15.5" r="13" fill="url(#${n}g)"/>
<rect x="6" y="14" width="33" height="32" rx="9.5" fill="${c2}" opacity=".28" filter="url(#${n}s)"/>
<g clip-path="url(#${n}c)"><circle cx="31.5" cy="15.5" r="13" fill="url(#${n}g)" filter="url(#${n}b)"/></g>
<rect x="5" y="11" width="33" height="32" rx="9.5" fill="url(#${n}p)"/>
<rect x="5.5" y="11.5" width="32" height="31" rx="9" fill="none" stroke="#fff" stroke-opacity=".85"/>
<g transform="translate(9.5 15)" fill="none" stroke="${c2}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">${glyph}</g>
</svg>`;
}
