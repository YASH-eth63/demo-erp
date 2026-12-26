# Installing the demo on the VPS

The demo runs **next to** production on the same server, in its own bench.
Production (`/home/frappe/frappe-bench`, erp.rndstore.in) is never changed.

| | Production | Demo |
|---|---|---|
| Folder | `/home/frappe/frappe-bench` | `/home/frappe/demo-bench` |
| Site | erp.rndstore.in | demo.rndstore.in |
| Database | its own | its own (new DB + DB user) |
| Web / socket.io | 8000 / 9000 | 8001 / 9001 |
| Redis queue / cache | 11000 / 13000 | 11001 / 13001 |
| Supervisor file | frappe-bench.conf | demo-bench.conf |
| nginx file | frappe-bench.conf | demo-bench.conf |
| Emails | sent | muted (`mute_emails`) |
| India Compliance API | your account | not connected |

## Before you start (once)

1. **DNS**: at your domain provider add an `A` record: name `demo`, value = the server's IP. Wait until
   `getent hosts demo.rndstore.in` on the server shows that IP.
2. **Space**: the demo needs about 2 GB RAM free while building and 6 GB disk.
   Check with `free -h` and `df -h /`.
3. **GitHub access**: `demo-erp` is public, nothing to do. The installer also fetches your private
   `rndstore_erp` with the same key production uses, so that already works.

## Install (one command)

`setup.sh` does everything: it pulls the demo from GitHub and installs it.
On the server, as your normal sudo user:

```bash
curl -fsSL https://raw.githubusercontent.com/YASH-eth63/demo-erp/main/setup.sh -o ~/setup.sh
```

```bash
sudo bash ~/setup.sh
```

It asks for two passwords on the screen (nothing is saved in the log):

* the MariaDB root password (the same one production uses)
* a **new** Administrator password for the demo site; keep it private

It takes 15 to 30 minutes. At the end it prints the demo link and the public demo login.
Everything ends up in **one folder**, like production's `~/frappe-bench`:

```
~/demo-bench/                 the whole demo (its own bench)
~/demo-bench/apps/rnd_demo/   the demo app: the folder we work in
~/demo-bench/sites/           the demo site
~/demo-bench/golden/          snapshot used by the nightly reset
```

After the first install you can delete the downloaded file (`rm ~/setup.sh`).
To update or finish an interrupted install, run the copy inside the bench:

```bash
sudo bash ~/demo-bench/apps/rnd_demo/setup.sh
```

It pulls the newest version (unless you have unsaved edits in `apps/rnd_demo`,
which it keeps) and skips finished steps.

### Options

Put them before `bash`, for example `sudo DEMO_PW='Try@2026' bash install.sh`.

| Variable | Default |
|---|---|
| `DEMO_DOMAIN` | demo.rndstore.in |
| `DEMO_PW` | Demo@<year>: public, printed on the login page |
| `DEMO_COMPANY` / `DEMO_ABBR` | R and D Control Systems (Demo) / RCSD |
| `RESET_TIME` | 03:00 (server time) |
| `WEB_PORT`, `SOCKETIO_PORT`, `REDIS_QUEUE_PORT`, `REDIS_CACHE_PORT` | 8001, 9001, 11001, 13001 |
| `WITH_SSL` | 1 (certbot, needs DNS ready) |
| `CERTBOT_EMAIL` | empty |

Running the script again is safe: finished steps are skipped.

## Every day

At `RESET_TIME` cron runs `scripts/reset_demo.sh`. It:

1. loads the golden snapshot (company, items, people, demo user), through the site's own database user;
2. restores uploaded files;
3. makes fresh invoices, payments, attendance and leave dated around today.

Log: `/home/frappe/demo-bench/logs/reset.log`. To reset right now:

```bash
sudo -u frappe bash /home/frappe/demo-bench/apps/rnd_demo/scripts/reset_demo.sh
```

## Update the demo after a new push

```bash
sudo -u frappe bash -lc "cd /home/frappe/demo-bench && bench update --pull --apps rnd_demo rndstore_erp --no-backup && bench --site demo.rndstore.in migrate"
```

```bash
sudo supervisorctl restart demo-bench:
```

If the sample data itself changed, rebuild the snapshot:

```bash
sudo -u frappe rm -rf /home/frappe/demo-bench/golden
```

```bash
sudo bash /home/frappe/demo-bench/apps/rnd_demo/scripts/install.sh
```

## Remove the demo completely

```bash
sudo rm -f /etc/nginx/conf.d/demo-bench.conf /etc/supervisor/conf.d/demo-bench.conf /etc/cron.d/rnd-demo-reset
```

```bash
sudo nginx -t && sudo systemctl reload nginx && sudo supervisorctl reread && sudo supervisorctl update
```

```bash
sudo -u frappe bash -lc "cd /home/frappe/demo-bench && bench drop-site demo.rndstore.in --no-backup"
```

```bash
sudo rm -rf /home/frappe/demo-bench
```

## What visitors can and cannot do

* They sign in as **Demo Visitor**, a normal user with sales, purchase, stock, accounts, HR and
  project roles. **No System Manager**: they cannot change settings, users or permissions.
* The demo user's password, email and enabled flag cannot be changed.
* Emails are muted, so nothing leaves the server.
* Everything they change is gone after the nightly reset.
