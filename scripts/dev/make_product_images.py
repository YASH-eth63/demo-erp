"""Draw the demo catalogue's product pictures as SVG files.

Run from the repo root:  python3 scripts/dev/make_product_images.py
Writes rnd_demo/public/images/products/<code>.svg. The pictures are original
flat illustrations on one 480 x 480 card so every item looks the same in lists
and the item grid.
"""

from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "rnd_demo" / "public" / "images" / "products"

CARD = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 480" width="480" height="480">
<defs>
  <radialGradient id="bg" cx="50%" cy="38%" r="70%">
    <stop offset="0" stop-color="{bg1}"/><stop offset="1" stop-color="{bg2}"/>
  </radialGradient>
  <linearGradient id="sheen" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".6" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
  {defs}
</defs>
<rect width="480" height="480" rx="40" fill="url(#bg)"/>
<ellipse cx="240" cy="{shadow_y}" rx="{shadow_rx}" ry="16" fill="#0b1a4a" opacity=".12"/>
{body}
</svg>
"""

ELECTRONIC_BG = ("#eef2fb", "#d9e1f5")
FURNITURE_BG = ("#f7f2ea", "#eadfcd")


def card(body, defs="", bg=ELECTRONIC_BG, shadow_y=392, shadow_rx=150):
	return CARD.format(bg1=bg[0], bg2=bg[1], defs=defs, body=body, shadow_y=shadow_y, shadow_rx=shadow_rx)


ITEMS = {}

# ------------------------------------------------------------------ electronics
ITEMS["laptop"] = card(
	defs='<linearGradient id="scr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2f56c8"/><stop offset="1" stop-color="#0b1a4a"/></linearGradient>',
	body="""
<rect x="110" y="112" width="260" height="176" rx="14" fill="#1d2433"/>
<rect x="122" y="124" width="236" height="150" rx="6" fill="url(#scr)"/>
<rect x="138" y="142" width="96" height="10" rx="5" fill="#fff" opacity=".85"/>
<rect x="138" y="162" width="150" height="8" rx="4" fill="#fff" opacity=".35"/>
<rect x="138" y="180" width="130" height="8" rx="4" fill="#fff" opacity=".35"/>
<rect x="138" y="206" width="56" height="48" rx="6" fill="#c9a253"/>
<rect x="204" y="214" width="56" height="40" rx="6" fill="#fff" opacity=".25"/>
<rect x="270" y="196" width="56" height="58" rx="6" fill="#fff" opacity=".4"/>
<path d="M84 300h312l-22 34H106z" fill="#cfd6e4"/>
<path d="M84 300h312v6H84z" fill="#e7ebf3"/>
<rect x="206" y="304" width="68" height="8" rx="4" fill="#aeb7c9"/>
<path d="M122 124h120L190 274h-68z" fill="url(#sheen)" opacity=".5"/>""",
)

ITEMS["monitor"] = card(
	defs='<linearGradient id="scr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5b7cf0"/><stop offset=".55" stop-color="#7a4fd8"/><stop offset="1" stop-color="#c9a253"/></linearGradient>',
	body="""
<rect x="78" y="96" width="324" height="204" rx="16" fill="#151a26"/>
<rect x="90" y="108" width="300" height="172" rx="8" fill="url(#scr)"/>
<circle cx="300" cy="170" r="46" fill="#fff" opacity=".18"/>
<circle cx="170" cy="220" r="64" fill="#fff" opacity=".12"/>
<rect x="224" y="300" width="32" height="56" fill="#9aa3b5"/>
<path d="M168 356h144l10 22H158z" fill="#c4cbd8"/>
<rect x="232" y="286" width="16" height="4" rx="2" fill="#3a4357"/>
<path d="M90 108h150L170 280H90z" fill="url(#sheen)" opacity=".45"/>""",
)

ITEMS["smartphone"] = card(
	defs='<linearGradient id="scr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22c3a6"/><stop offset="1" stop-color="#1a3480"/></linearGradient>',
	body="""
<rect x="164" y="70" width="152" height="300" rx="28" fill="#121722"/>
<rect x="174" y="80" width="132" height="280" rx="20" fill="url(#scr)"/>
<rect x="216" y="88" width="48" height="12" rx="6" fill="#121722"/>
<g fill="#fff">
<rect x="190" y="130" width="30" height="30" rx="9" opacity=".9"/><rect x="225" y="130" width="30" height="30" rx="9" opacity=".6"/><rect x="260" y="130" width="30" height="30" rx="9" opacity=".75"/>
<rect x="190" y="170" width="30" height="30" rx="9" opacity=".5"/><rect x="225" y="170" width="30" height="30" rx="9" opacity=".85"/><rect x="260" y="170" width="30" height="30" rx="9" opacity=".55"/>
<rect x="190" y="210" width="30" height="30" rx="9" opacity=".7"/><rect x="225" y="210" width="30" height="30" rx="9" opacity=".45"/><rect x="260" y="210" width="30" height="30" rx="9" opacity=".8"/>
</g>
<rect x="200" y="330" width="80" height="6" rx="3" fill="#fff" opacity=".7"/>
<path d="M174 80h70L190 360h-16z" fill="url(#sheen)" opacity=".4"/>""",
	shadow_rx=95,
)

ITEMS["tablet"] = card(
	defs='<linearGradient id="scr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffb46b"/><stop offset="1" stop-color="#e2557a"/></linearGradient>',
	body="""
<rect x="106" y="86" width="268" height="290" rx="26" fill="#dfe4ee"/>
<rect x="118" y="98" width="244" height="266" rx="16" fill="url(#scr)"/>
<circle cx="240" cy="92" r="3" fill="#9aa3b5"/>
<path d="M150 300c30-60 60-20 90-70s60 10 90-40" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity=".85"/>
<rect x="146" y="128" width="110" height="12" rx="6" fill="#fff" opacity=".9"/>
<rect x="146" y="150" width="70" height="10" rx="5" fill="#fff" opacity=".55"/>
<path d="M118 98h120L170 364h-52z" fill="url(#sheen)" opacity=".45"/>""",
	shadow_rx=130,
)

ITEMS["headphones"] = card(
	defs='<linearGradient id="cup" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2f56c8"/><stop offset="1" stop-color="#0b1a4a"/></linearGradient>',
	body="""
<path d="M128 260v-40a112 112 0 0 1 224 0v40" fill="none" stroke="#1d2433" stroke-width="22" stroke-linecap="round"/>
<path d="M140 224a100 100 0 0 1 200 0" fill="none" stroke="#c9a253" stroke-width="6" stroke-linecap="round" opacity=".9"/>
<rect x="100" y="236" width="70" height="120" rx="32" fill="url(#cup)"/>
<rect x="310" y="236" width="70" height="120" rx="32" fill="url(#cup)"/>
<rect x="160" y="250" width="22" height="92" rx="11" fill="#2a3144"/>
<rect x="298" y="250" width="22" height="92" rx="11" fill="#2a3144"/>
<rect x="112" y="252" width="16" height="60" rx="8" fill="#fff" opacity=".25"/>
<rect x="322" y="252" width="16" height="60" rx="8" fill="#fff" opacity=".25"/>""",
)

ITEMS["keyboard"] = card(
	body="""
<rect x="62" y="186" width="356" height="140" rx="18" fill="#2a3144"/>
<rect x="62" y="186" width="356" height="132" rx="18" fill="#353e55"/>
<g fill="#e9edf5">
""" + "".join(f'<rect x="{80 + c * 32}" y="{204 + r * 30}" width="26" height="24" rx="5"/>' for r in range(3) for c in range(10))
	+ """
<rect x="144" y="294" width="190" height="20" rx="5"/>
<rect x="80" y="294" width="58" height="20" rx="5"/><rect x="340" y="294" width="60" height="20" rx="5"/>
</g>
<rect x="368" y="204" width="26" height="24" rx="5" fill="#c9a253"/>""",
	shadow_y=344, shadow_rx=180,
)

ITEMS["mouse"] = card(
	defs='<linearGradient id="m" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f4f6fb"/><stop offset="1" stop-color="#b8c1d4"/></linearGradient>',
	body="""
<path d="M240 96c62 0 96 48 96 120v64c0 62-42 102-96 102s-96-40-96-102v-64c0-72 34-120 96-120z" fill="url(#m)" stroke="#9aa3b5" stroke-width="2"/>
<path d="M240 96v104" stroke="#9aa3b5" stroke-width="3"/>
<path d="M144 200h192" stroke="#9aa3b5" stroke-width="2" opacity=".6"/>
<rect x="231" y="128" width="18" height="40" rx="9" fill="#2f56c8"/>
<path d="M172 140c10-22 30-34 56-38" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round" opacity=".8"/>""",
	shadow_y=394, shadow_rx=100,
)

ITEMS["smartwatch"] = card(
	defs='<linearGradient id="scr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1a3480"/><stop offset="1" stop-color="#070f2b"/></linearGradient>',
	body="""
<rect x="196" y="58" width="88" height="110" rx="20" fill="#c9a253"/>
<rect x="196" y="312" width="88" height="110" rx="20" fill="#c9a253"/>
<rect x="160" y="150" width="160" height="180" rx="44" fill="#1d2433"/>
<rect x="174" y="164" width="132" height="152" rx="34" fill="url(#scr)"/>
<rect x="320" y="210" width="12" height="44" rx="6" fill="#9aa3b5"/>
<circle cx="240" cy="240" r="46" fill="none" stroke="#22c3a6" stroke-width="10" stroke-dasharray="210 300" stroke-linecap="round" transform="rotate(-90 240 240)"/>
<text x="240" y="250" text-anchor="middle" font-family="Inter,Arial,sans-serif" font-size="30" font-weight="700" fill="#fff">10:08</text>""",
	shadow_rx=90,
)

ITEMS["speaker"] = card(
	defs='<linearGradient id="sp" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3a4357"/><stop offset="1" stop-color="#151a26"/></linearGradient>',
	body="""
<rect x="150" y="80" width="180" height="300" rx="40" fill="url(#sp)"/>
<circle cx="240" cy="160" r="40" fill="#0b0f18"/><circle cx="240" cy="160" r="24" fill="#2a3144"/><circle cx="240" cy="160" r="8" fill="#c9a253"/>
<circle cx="240" cy="282" r="64" fill="#0b0f18"/><circle cx="240" cy="282" r="44" fill="#2a3144"/><circle cx="240" cy="282" r="14" fill="#c9a253"/>
<rect x="164" y="94" width="18" height="120" rx="9" fill="#fff" opacity=".12"/>""",
	shadow_rx=110,
)

ITEMS["router"] = card(
	body="""
<rect x="150" y="104" width="12" height="130" rx="6" fill="#2a3144" transform="rotate(-12 156 234)"/>
<rect x="318" y="104" width="12" height="130" rx="6" fill="#2a3144" transform="rotate(12 324 234)"/>
<rect x="234" y="92" width="12" height="140" rx="6" fill="#2a3144"/>
<path d="M100 250h280l26 76H74z" fill="#e7ebf3"/>
<path d="M74 326h332v26a10 10 0 0 1-10 10H84a10 10 0 0 1-10-10z" fill="#cfd6e4"/>
<g fill="#22c3a6"><circle cx="140" cy="300" r="7"/><circle cx="170" cy="300" r="7"/><circle cx="200" cy="300" r="7"/></g>
<circle cx="230" cy="300" r="7" fill="#c9a253"/>
<path d="M290 296h70" stroke="#9aa3b5" stroke-width="6" stroke-linecap="round"/>""",
	shadow_y=378, shadow_rx=170,
)

ITEMS["printer"] = card(
	body="""
<rect x="150" y="92" width="180" height="90" rx="6" fill="#fff" stroke="#cfd6e4" stroke-width="3"/>
<path d="M172 120h120M172 140h90" stroke="#aeb7c9" stroke-width="6" stroke-linecap="round"/>
<rect x="86" y="170" width="308" height="150" rx="22" fill="#2a3144"/>
<rect x="86" y="170" width="308" height="40" rx="20" fill="#353e55"/>
<rect x="130" y="276" width="220" height="16" rx="8" fill="#151a26"/>
<path d="M140 284h200v70H140z" fill="#fff" stroke="#cfd6e4" stroke-width="3"/>
<path d="M162 310h130M162 330h96" stroke="#aeb7c9" stroke-width="6" stroke-linecap="round"/>
<circle cx="350" cy="230" r="9" fill="#22c3a6"/><rect x="300" y="224" width="36" height="12" rx="6" fill="#4a5470"/>""",
	shadow_y=380, shadow_rx=170,
)

ITEMS["camera"] = card(
	defs='<radialGradient id="lens" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#5b7cf0"/><stop offset=".5" stop-color="#1a3480"/><stop offset="1" stop-color="#070f2b"/></radialGradient>',
	body="""
<path d="M190 128h100l18 30H172z" fill="#2a3144"/>
<rect x="82" y="150" width="316" height="200" rx="28" fill="#1d2433"/>
<rect x="82" y="150" width="316" height="44" rx="22" fill="#2a3144"/>
<circle cx="240" cy="258" r="86" fill="#c9d0de"/>
<circle cx="240" cy="258" r="72" fill="#151a26"/>
<circle cx="240" cy="258" r="54" fill="url(#lens)"/>
<circle cx="220" cy="238" r="14" fill="#fff" opacity=".55"/>
<rect x="320" y="170" width="44" height="16" rx="8" fill="#c9a253"/>
<circle cx="120" cy="174" r="10" fill="#e2557a"/>""",
	shadow_rx=170,
)

ITEMS["plc"] = card(
	body="""
<rect x="96" y="110" width="288" height="260" rx="18" fill="#e7ebf3" stroke="#b8c1d4" stroke-width="3"/>
<rect x="96" y="110" width="288" height="46" rx="18" fill="#1a3480"/>
<rect x="96" y="140" width="288" height="16" fill="#1a3480"/>
<text x="120" y="141" font-family="Inter,Arial,sans-serif" font-size="20" font-weight="700" fill="#fff">PLC-16</text>
<g fill="#2a3144">""" + "".join(f'<rect x="{118 + i * 30}" y="176" width="20" height="22" rx="3"/>' for i in range(9)) + """</g>
<g>""" + "".join(f'<circle cx="{128 + i * 30}" cy="216" r="6" fill="{c}"/>' for i, c in enumerate(["#22c3a6", "#22c3a6", "#c9a253", "#22c3a6", "#aeb7c9", "#22c3a6", "#e2557a", "#22c3a6", "#aeb7c9"])) + """</g>
<rect x="120" y="240" width="140" height="80" rx="8" fill="#0b1a4a"/>
<path d="M134 296l20-22 20 14 20-30 20 18 20-10" fill="none" stroke="#22c3a6" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
<g fill="#2a3144">""" + "".join(f'<rect x="{118 + i * 30}" y="338" width="20" height="22" rx="3"/>' for i in range(9)) + """</g>
<rect x="280" y="244" width="84" height="16" rx="8" fill="#c9a253"/><rect x="280" y="272" width="60" height="12" rx="6" fill="#aeb7c9"/>""",
	shadow_rx=170,
)

ITEMS["relay"] = card(
	body="""
<rect x="88" y="150" width="304" height="200" rx="14" fill="#1f6f5c"/>
<g fill="#c9a253">""" + "".join(f'<circle cx="{110 + i * 20}" cy="334" r="5"/>' for i in range(14)) + """</g>
""" + "".join(
		f'<rect x="{110 + i * 70}" y="186" width="56" height="78" rx="8" fill="#2f56c8"/><rect x="{116 + i * 70}" y="194" width="44" height="14" rx="4" fill="#fff" opacity=".85"/><rect x="{118 + i * 70}" y="276" width="40" height="22" rx="4" fill="#151a26"/><circle cx="{138 + i * 70}" cy="248" r="6" fill="#22c3a6"/>'
		for i in range(4)
	),
	shadow_y=372, shadow_rx=170,
)

# ------------------------------------------------------------------ furniture
ITEMS["office_chair"] = card(
	bg=FURNITURE_BG,
	defs='<linearGradient id="seat" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2f56c8"/><stop offset="1" stop-color="#0b1a4a"/></linearGradient>',
	body="""
<rect x="170" y="70" width="140" height="160" rx="50" fill="url(#seat)"/>
<rect x="186" y="86" width="30" height="110" rx="15" fill="#fff" opacity=".15"/>
<rect x="228" y="226" width="24" height="40" fill="#2a3144"/>
<rect x="132" y="232" width="18" height="70" rx="9" fill="#2a3144"/><rect x="330" y="232" width="18" height="70" rx="9" fill="#2a3144"/>
<rect x="132" y="230" width="60" height="14" rx="7" fill="#2a3144"/><rect x="288" y="230" width="60" height="14" rx="7" fill="#2a3144"/>
<rect x="146" y="258" width="188" height="44" rx="22" fill="url(#seat)"/>
<rect x="232" y="300" width="16" height="50" fill="#9aa3b5"/>
<path d="M240 350l-90 22M240 350l90 22M240 350l-50 34M240 350l50 34M240 350v38" stroke="#2a3144" stroke-width="10" stroke-linecap="round"/>
<g fill="#151a26"><circle cx="150" cy="376" r="10"/><circle cx="330" cy="376" r="10"/><circle cx="190" cy="388" r="10"/><circle cx="290" cy="388" r="10"/><circle cx="240" cy="392" r="10"/></g>""",
	shadow_y=404, shadow_rx=130,
)

ITEMS["desk"] = card(
	bg=FURNITURE_BG,
	defs='<linearGradient id="wood" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#b98b55"/><stop offset="1" stop-color="#8a6a2f"/></linearGradient>',
	body="""
<path d="M60 200h360l-20 28H80z" fill="url(#wood)"/>
<rect x="60" y="188" width="360" height="16" rx="4" fill="#d1a873"/>
<rect x="84" y="228" width="14" height="150" fill="#2a3144"/>
<rect x="382" y="228" width="14" height="150" fill="#2a3144"/>
<rect x="276" y="228" width="106" height="120" rx="6" fill="#e7dcc8" stroke="#c7b493" stroke-width="2"/>
<path d="M276 268h106M276 308h106" stroke="#c7b493" stroke-width="2"/>
<rect x="316" y="244" width="26" height="6" rx="3" fill="#8a6a2f"/><rect x="316" y="284" width="26" height="6" rx="3" fill="#8a6a2f"/><rect x="316" y="324" width="26" height="6" rx="3" fill="#8a6a2f"/>
<rect x="130" y="128" width="96" height="62" rx="6" fill="#1d2433"/><rect x="136" y="134" width="84" height="48" rx="3" fill="#2f56c8"/>
<rect x="170" y="190" width="16" height="0" fill="#000"/>
<rect x="300" y="160" width="30" height="30" rx="6" fill="#22c3a6"/><path d="M315 160c0-30 20-36 24-40" stroke="#1f6f5c" stroke-width="5" fill="none"/>""",
	shadow_y=386, shadow_rx=190,
)

ITEMS["sofa"] = card(
	bg=FURNITURE_BG,
	defs='<linearGradient id="fab" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3d6a8f"/><stop offset="1" stop-color="#23425e"/></linearGradient>',
	body="""
<rect x="96" y="150" width="288" height="120" rx="30" fill="url(#fab)"/>
<rect x="66" y="206" width="70" height="130" rx="28" fill="#2b4f6e"/>
<rect x="344" y="206" width="70" height="130" rx="28" fill="#2b4f6e"/>
<rect x="124" y="250" width="232" height="80" rx="22" fill="#3d6a8f"/>
<path d="M240 254v72" stroke="#2b4f6e" stroke-width="4"/>
<rect x="150" y="176" width="70" height="60" rx="16" fill="#c9a253"/>
<rect x="262" y="176" width="70" height="60" rx="16" fill="#e6cf99"/>
<rect x="96" y="336" width="14" height="30" rx="4" fill="#5a3f1d"/><rect x="370" y="336" width="14" height="30" rx="4" fill="#5a3f1d"/>""",
	shadow_y=376, shadow_rx=180,
)

ITEMS["bookshelf"] = card(
	bg=FURNITURE_BG,
	body="""
<rect x="136" y="64" width="208" height="330" rx="8" fill="#8a6a2f"/>
<rect x="148" y="76" width="184" height="306" fill="#f3ead9"/>
<path d="M148 152h184M148 228h184M148 304h184" stroke="#8a6a2f" stroke-width="10"/>
<g>
<rect x="160" y="96" width="18" height="52" fill="#2f56c8"/><rect x="180" y="104" width="14" height="44" fill="#c9a253"/><rect x="196" y="92" width="20" height="56" fill="#1f6f5c"/><rect x="220" y="110" width="40" height="38" rx="4" fill="#e2557a" transform="rotate(-12 240 130)"/>
<rect x="160" y="176" width="16" height="48" fill="#e6cf99"/><rect x="178" y="170" width="20" height="54" fill="#0b1a4a"/><rect x="200" y="180" width="14" height="44" fill="#7a4fd8"/><circle cx="290" cy="204" r="18" fill="#22c3a6"/>
<rect x="250" y="250" width="18" height="50" fill="#2f56c8"/><rect x="270" y="258" width="14" height="42" fill="#c9a253"/><rect x="286" y="246" width="22" height="54" fill="#3d6a8f"/><rect x="164" y="270" width="60" height="30" rx="6" fill="#aeb7c9"/>
<rect x="164" y="330" width="150" height="46" rx="6" fill="#e7dcc8"/><circle cx="240" cy="353" r="5" fill="#8a6a2f"/>
</g>""",
	shadow_y=402, shadow_rx=130,
)

ITEMS["filing_cabinet"] = card(
	bg=FURNITURE_BG,
	defs='<linearGradient id="met" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#cfd6e4"/><stop offset="1" stop-color="#9aa3b5"/></linearGradient>',
	body="""
<rect x="160" y="70" width="160" height="320" rx="10" fill="url(#met)"/>
""" + "".join(
		f'<rect x="172" y="{84 + i * 100}" width="136" height="88" rx="6" fill="#e7ebf3" stroke="#aeb7c9" stroke-width="2"/><rect x="214" y="{116 + i * 100}" width="52" height="12" rx="6" fill="#4a5470"/><rect x="226" y="{98 + i * 100}" width="28" height="10" rx="2" fill="#fff" stroke="#aeb7c9"/>'
		for i in range(3)
	),
	shadow_y=398, shadow_rx=110,
)

ITEMS["conference_table"] = card(
	bg=FURNITURE_BG,
	defs='<linearGradient id="wood" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d1a873"/><stop offset="1" stop-color="#8a6a2f"/></linearGradient>',
	body="""
<g fill="#2b4f6e">
<rect x="120" y="150" width="50" height="60" rx="16"/><rect x="215" y="140" width="50" height="60" rx="16"/><rect x="310" y="150" width="50" height="60" rx="16"/>
<rect x="120" y="300" width="50" height="60" rx="16"/><rect x="215" y="310" width="50" height="60" rx="16"/><rect x="310" y="300" width="50" height="60" rx="16"/>
</g>
<ellipse cx="240" cy="256" rx="180" ry="70" fill="#5a3f1d"/>
<ellipse cx="240" cy="248" rx="180" ry="70" fill="url(#wood)"/>
<ellipse cx="200" cy="232" rx="90" ry="22" fill="#fff" opacity=".18"/>
<rect x="196" y="236" width="40" height="26" rx="4" fill="#1d2433"/><circle cx="290" cy="248" r="12" fill="#fff"/><circle cx="290" cy="248" r="6" fill="#c9a253"/>""",
	shadow_y=380, shadow_rx=190,
)

ITEMS["table_lamp"] = card(
	bg=FURNITURE_BG,
	defs='<linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f3d58c"/><stop offset="1" stop-color="#c9a253"/></linearGradient><radialGradient id="glow" cx="50%" cy="0%" r="80%"><stop offset="0" stop-color="#fff3c4" stop-opacity=".9"/><stop offset="1" stop-color="#fff3c4" stop-opacity="0"/></radialGradient>',
	body="""
<path d="M150 210h180l70 150H80z" fill="url(#glow)" opacity=".7"/>
<path d="M180 90h120l40 120H140z" fill="url(#shade)"/>
<path d="M180 90h40l-20 120h-60z" fill="#fff" opacity=".25"/>
<rect x="232" y="210" width="16" height="130" rx="8" fill="#2a3144"/>
<ellipse cx="240" cy="356" rx="70" ry="18" fill="#2a3144"/>
<ellipse cx="240" cy="350" rx="70" ry="18" fill="#3a4357"/>""",
	shadow_y=380, shadow_rx=110,
)

ITEMS["bar_stool"] = card(
	bg=FURNITURE_BG,
	body="""
<ellipse cx="240" cy="132" rx="90" ry="26" fill="#5a3f1d"/>
<ellipse cx="240" cy="124" rx="90" ry="26" fill="#b98b55"/>
<ellipse cx="220" cy="118" rx="40" ry="8" fill="#fff" opacity=".25"/>
<path d="M176 146 150 384M304 146l26 238M206 152l-10 232M274 152l10 232" stroke="#2a3144" stroke-width="12" stroke-linecap="round"/>
<ellipse cx="240" cy="290" rx="78" ry="16" fill="none" stroke="#c9a253" stroke-width="8"/>""",
	shadow_y=394, shadow_rx=110,
)


def main():
	OUT.mkdir(parents=True, exist_ok=True)
	for code, svg in ITEMS.items():
		(OUT / f"{code}.svg").write_text(svg)
	print(f"{len(ITEMS)} pictures written to {OUT}")


if __name__ == "__main__":
	main()
