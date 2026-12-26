"""Draw the demo employees' profile pictures as SVG files.

Run from the repo root:  python3 scripts/dev/make_avatars.py
Writes rnd_demo/public/images/avatars/a01.svg … a32.svg. The faces are
original flat illustrations, made from a few parts (skin, hair, clothes,
glasses, beard) so no picture shows a real person.
"""

import random
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "rnd_demo" / "public" / "images" / "avatars"

SKIN = ["#f6d3b3", "#eab68f", "#d79b6e", "#b97a4f", "#8d5a37", "#f1c6a0"]
HAIR = ["#1f1a17", "#3b2a20", "#5b3a24", "#8a5a33", "#2b2b33", "#6b6b72", "#a8712f"]
BG = [("#dfe7ff", "#b9c8ff"), ("#fde9c8", "#f3cf8c"), ("#d7f3e8", "#a6e3cb"), ("#f9dde6", "#f1b3c6"),
      ("#e6e0fb", "#c7b8f5"), ("#d9f0fb", "#a9dcf3"), ("#ece9e4", "#d6cfc4")]
TOP = ["#1f3a8a", "#c9a24a", "#2f6f5e", "#7a3550", "#3d4a63", "#5b7cf0", "#e0e4ec", "#14245c"]

# (gender hint, hair style): long/bun styles are used for the women's names.
STYLES_F = ["long", "bun", "bob", "long_wave", "pony"]
STYLES_M = ["short", "side", "crop", "curly", "bald"]


def hair_back(style, c):
	if style == "long":
		return f'<path d="M58 92c0-40 22-58 42-58s42 18 42 58v62H58z" fill="{c}"/>'
	if style == "long_wave":
		return f'<path d="M54 96c0-42 24-62 46-62s46 20 46 62c0 30 8 44 0 62H54c-8-18 0-32 0-62z" fill="{c}"/>'
	if style == "bob":
		return f'<path d="M60 92c0-38 20-56 40-56s40 18 40 56v30H60z" fill="{c}"/>'
	if style == "bun":
		return f'<circle cx="100" cy="32" r="16" fill="{c}"/>'
	if style == "pony":
		return f'<path d="M134 70c18 10 20 44 8 66l-10-6c8-18 6-40-6-52z" fill="{c}"/>'
	return ""


def hair_front(style, c):
	if style in ("long", "long_wave", "bob", "bun", "pony"):
		return f'<path d="M66 82c2-26 16-40 34-40s32 14 34 40c-10-14-26-20-44-18-10 2-18 8-24 18z" fill="{c}"/>'
	if style == "short":
		return f'<path d="M66 80c0-26 16-40 34-40s34 14 34 40c-6-10-14-14-22-14H86c-10 0-16 4-20 14z" fill="{c}"/>'
	if style == "side":
		return f'<path d="M66 82c-2-28 16-44 36-44 20 0 34 16 32 42-14-16-40-18-68 2z" fill="{c}"/>'
	if style == "crop":
		return f'<path d="M68 76c2-22 16-34 32-34s30 12 32 34c-8-6-20-9-32-9s-24 3-32 9z" fill="{c}"/>'
	if style == "curly":
		dots = "".join(f'<circle cx="{x}" cy="{y}" r="9" fill="{c}"/>' for x, y in
			[(72, 70), (82, 56), (96, 50), (110, 52), (124, 60), (130, 74), (68, 82)])
		return dots
	return ""  # bald


def _lum(hex_colour):
	r, g, b = (int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5))
	return 0.2126 * r + 0.7152 * g + 0.0722 * b


def avatar(i, rng, female):
	bg = rng.choice(BG)
	skin = rng.choice(SKIN)
	# Hair must stand out from the face, or long hair swallows it.
	hair = rng.choice([h for h in HAIR if abs(_lum(h) - _lum(skin)) > 0.22] or HAIR[:1])
	top = rng.choice(TOP)
	style = rng.choice(STYLES_F if female else STYLES_M)
	glasses = rng.random() < 0.28
	beard = (not female) and rng.random() < 0.3
	collar = "#fff" if top != "#e0e4ec" else "#1f3a8a"
	parts = [
		f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{bg[0]}"/><stop offset="1" stop-color="{bg[1]}"/></linearGradient>'
		f'<clipPath id="c"><circle cx="100" cy="100" r="100"/></clipPath></defs>',
		'<g clip-path="url(#c)">',
		'<rect width="200" height="200" fill="url(#g)"/>',
		hair_back(style, hair),
		f'<path d="M30 200c4-36 30-56 70-56s66 20 70 56z" fill="{top}"/>',
		f'<path d="M86 144h28l-14 20z" fill="{collar}" opacity=".9"/>',
		f'<rect x="88" y="118" width="24" height="30" rx="10" fill="{skin}"/>',
		f'<rect x="88" y="128" width="24" height="8" fill="#000" opacity=".08"/>',
		f'<ellipse cx="66" cy="96" rx="7" ry="10" fill="{skin}"/><ellipse cx="134" cy="96" rx="7" ry="10" fill="{skin}"/>',
		f'<ellipse cx="100" cy="90" rx="34" ry="40" fill="{skin}"/>',
	]
	if beard:
		parts.append(f'<path d="M68 96c2 30 16 36 32 36s30-6 32-36c-6 12-18 16-32 16s-26-4-32-16z" fill="{hair}" opacity=".9"/>')
	parts += [
		'<ellipse cx="87" cy="94" rx="3.6" ry="4.2" fill="#1d2433"/><ellipse cx="113" cy="94" rx="3.6" ry="4.2" fill="#1d2433"/>',
		f'<path d="M80 84q7-4 14 0M106 84q7-4 14 0" stroke="{hair}" stroke-width="3" fill="none" stroke-linecap="round"/>',
		'<path d="M100 98v10h-4" stroke="#000" stroke-opacity=".18" stroke-width="2.4" fill="none" stroke-linecap="round"/>',
		'<path d="M90 114q10 7 20 0" stroke="#7a2e2e" stroke-width="3" fill="none" stroke-linecap="round"/>',
		'<ellipse cx="78" cy="106" rx="6" ry="3.5" fill="#ff7a7a" opacity=".18"/><ellipse cx="122" cy="106" rx="6" ry="3.5" fill="#ff7a7a" opacity=".18"/>',
		hair_front(style, hair),
	]
	if glasses:
		parts.append('<g fill="none" stroke="#1d2433" stroke-width="2.6"><rect x="74" y="86" width="22" height="16" rx="6"/>'
			'<rect x="104" y="86" width="22" height="16" rx="6"/><path d="M96 93h8"/></g>')
	parts.append("</g>")
	return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="200" height="200">{"".join(parts)}</svg>\n'


def main():
	OUT.mkdir(parents=True, exist_ok=True)
	rng = random.Random(42)
	for i in range(1, 33):
		female = i % 2 == 0  # even numbers are used for women's names in demo_data
		(OUT / f"a{i:02d}.svg").write_text(avatar(i, rng, female))
	print(f"32 avatars written to {OUT}")


if __name__ == "__main__":
	main()
