# Design notes

## Icons

`rnd_demo/public/js/glass_icons.js` draws every launcher, dashboard and front-page icon:
a coloured circle behind a frosted pane, with a line glyph on the pane. One canvas, one pane
and one stroke width for all of them, so the set reads as one family; only the colour changes
with the meaning (sales blue, HR rose, accounts green, payroll gold, and so on).

The icons are original work in the glassmorphism style. The Figma community file
"20 Glassmorphism Icon" could not be opened from the build machine. To use its icons instead,
export them as SVG and replace the output of `glassIcon(key)` for each key
(follow that file's licence and credit its author if it asks for that).

## HR dashboard and front page

The HR dashboard (`/app/rnd-hr`) and the front page (`/`) follow the usual layout of HR suites:
a greeting band with quick actions, four key figures, attendance trend, department split,
leave requests, celebrations and a people directory. Built from scratch on Frappe's own chart
and avatar components, so they follow the light and dark theme.
The SmartHR Figma kit could not be opened either; exported screens can be matched later.

## Pictures

* `scripts/dev/make_product_images.py`: 22 product illustrations (14 electronics/automation, 8 furniture).
* `scripts/dev/make_avatars.py`: 32 illustrated faces. No photos of real people are used.

Both write SVG into `rnd_demo/public/images`. Run them again after editing.

## White label

* `rnd_demo/translations/en.csv` renames visible product names (ERPNext, Frappe HR, …).
* `rnd_demo/install.py` turns off onboarding, sign-up and the "Powered by" footer.
* `/apps` (Frappe's own app chooser) redirects to the R&D launcher.
* The About dialog is replaced with the R&D one.
