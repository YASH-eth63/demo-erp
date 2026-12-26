# R&D store.in ERP: Demo

A white-labelled, public demo of the R&D store.in ERP (ERPNext + HRMS on Frappe v15).

What this app adds on top of `rndstore_erp`:

- **Demo login**: the login page shows the demo credentials and a one-click "Try the demo" button.
- **Demo guard**: the demo user cannot change its password, email or enabled state.
- **Daily reset**: a nightly cron restores a golden snapshot (see `scripts/reset_demo.sh`).
- **White label**: ERPNext / Frappe names are relabelled through translations; onboarding, signup and the "Powered by" footer are switched off.
- **Glassmorphism icon set** for the app launcher (`/app/rnd-apps`).
- **HR dashboard** (`/app/rnd-hr`) and a public HR front page (`/`).
- **Sample data**: electronics and furniture items with original illustrations, customers, suppliers, invoices, employees, attendance and leave.

## Install on a VPS (isolated from production)

```bash
curl -fsSL https://raw.githubusercontent.com/YASH-eth63/demo-erp/main/setup.sh -o ~/setup.sh
```

```bash
sudo bash ~/setup.sh
```

Everything lives in `~/demo-bench` (the app is `~/demo-bench/apps/rnd_demo`).
Later updates: `sudo bash ~/demo-bench/apps/rnd_demo/setup.sh`

Read `docs/INSTALL.md` first. The script builds a separate bench in `/home/frappe/demo-bench`
on its own ports, so the production bench is never touched.

## Licence

The app code is proprietary (see `license.txt`). ERPNext, Frappe and HRMS are GPL-3 and are used unchanged.
