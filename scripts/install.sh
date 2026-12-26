#!/usr/bin/env bash
# One-shot installer for the public demo, on the same VPS as production but
# fully separate from it.
#
#   sudo bash install.sh
#
# What it builds
#   /home/frappe/demo-bench        its own bench, Python env, apps and assets
#   site demo.rndstore.in          its own database and database user
#   ports 8001 / 9001 / 11001 / 13001 (web, socket.io, redis queue, redis cache)
#   /etc/supervisor/conf.d/demo-bench.conf   -> demo-bench/config/supervisor.conf
#   /etc/nginx/conf.d/demo-bench.conf        -> demo-bench/config/nginx.conf
#   /etc/cron.d/rnd-demo-reset     nightly reset to the golden snapshot
#
# What it never touches
#   the production bench, its sites, its supervisor programs or its nginx file.
#   nginx is reloaded only after `nginx -t` passes; if it fails the demo's
#   nginx link is removed again and production keeps running unchanged.
#
# Passwords are asked for on the terminal and are never written to the log.
# Settings can be changed with environment variables, e.g.
#   sudo DEMO_DOMAIN=demo.example.com bash install.sh
#
# Rerunning is safe: finished steps are skipped.

set -Eeuo pipefail

# ------------------------------------------------------------------ settings
DEMO_DOMAIN="${DEMO_DOMAIN:-demo.rndstore.in}"
FRAPPE_USER="${FRAPPE_USER:-frappe}"
FRAPPE_HOME="$(getent passwd "$FRAPPE_USER" | cut -d: -f6 || true)"
DEMO_BENCH="${DEMO_BENCH:-$FRAPPE_HOME/demo-bench}"
PROD_BENCH="${PROD_BENCH:-$FRAPPE_HOME/frappe-bench}"
FRAPPE_BRANCH="${FRAPPE_BRANCH:-version-15}"

WEB_PORT="${WEB_PORT:-8001}"
SOCKETIO_PORT="${SOCKETIO_PORT:-9001}"
REDIS_QUEUE_PORT="${REDIS_QUEUE_PORT:-11001}"
REDIS_CACHE_PORT="${REDIS_CACHE_PORT:-13001}"

# rndstore_erp is private: by default it is copied from production's own folder
# (read only), so no GitHub login is needed and the demo runs the same version.
# demo-erp is public: plain HTTPS, no key needed.
RNDSTORE_REPO="${RNDSTORE_REPO:-}"   # default: production's own copy (read only), see below
DEMO_REPO="${DEMO_REPO:-https://github.com/YASH-eth63/demo-erp.git}"
DEMO_REPO_BRANCH="${DEMO_REPO_BRANCH:-main}"

DEMO_COMPANY="${DEMO_COMPANY:-R and D Control Systems (Demo)}"
DEMO_ABBR="${DEMO_ABBR:-RCSD}"
DEMO_USER="${DEMO_USER:-demo@rndstore.in}"
RESET_TIME="${RESET_TIME:-03:00}"        # server time zone
WITH_SSL="${WITH_SSL:-1}"
CERTBOT_EMAIL="${CERTBOT_EMAIL:-}"       # empty: certbot asks

LOG=/var/log/rnd-demo-install.log

# ------------------------------------------------------------------ helpers
c_ok=$'\e[32m'; c_warn=$'\e[33m'; c_err=$'\e[31m'; c_off=$'\e[0m'
step_no=0
step() { step_no=$((step_no + 1)); printf '\n%s== %d. %s%s\n' "$c_ok" "$step_no" "$*" "$c_off" | tee -a "$LOG"; }
info() { printf '   %s\n' "$*" | tee -a "$LOG"; }
warn() { printf '   %sWARNING: %s%s\n' "$c_warn" "$*" "$c_off" | tee -a "$LOG"; }
die()  { printf '\n%sERROR: %s%s\n' "$c_err" "$*" "$c_off" | tee -a "$LOG" >&2; exit 1; }
trap 'die "line $LINENO failed: $BASH_COMMAND  (log: $LOG)"' ERR

# Run as the frappe user with a login shell (bench lives in ~/.local/bin).
as_frappe() { sudo -u "$FRAPPE_USER" -H bash -lc "$1"; }
in_bench() { as_frappe "cd '$DEMO_BENCH' && $1"; }
logged() { "$@" 2>&1 | tee -a "$LOG"; }

# The demo's nginx file. --log_format none: nginx's standard log format (bench's
# default "main" only exists if nginx.conf defines it, and this server's does not).
# Without IPv6 on the server, the [::] listeners are dropped.
make_nginx_conf() {
	logged in_bench "bench setup nginx --yes --logging combined --log_format none"
	if [[ ! -s /proc/net/if_inet6 ]]; then
		in_bench "sed -i '/listen \[::\]/d' config/nginx.conf"
		info "no IPv6 here, demo nginx listens on IPv4 only"
	fi
}

port_free() { [[ -z "$(ss -ltnH "( sport = :$1 )" 2>/dev/null)" ]]; }

ask_secret() {  # ask_secret VAR "prompt" [min_len]
	local __var=$1 __prompt=$2 __min=${3:-8} a b
	while true; do
		read -rsp "   $__prompt: " a </dev/tty; echo
		[[ ${#a} -ge $__min ]] || { echo "   At least $__min characters, please."; continue; }
		read -rsp "   Again: " b </dev/tty; echo
		[[ "$a" == "$b" ]] && break
		echo "   They do not match, try again."
	done
	printf -v "$__var" '%s' "$a"
}

# ------------------------------------------------------------------ 0. checks
: >>"$LOG"; chmod 600 "$LOG"
printf '\n%sR&D store.in ERP demo installer%s  (%s)\n' "$c_ok" "$c_off" "$(date '+%F %T')" | tee -a "$LOG"

step "Checks"
[[ $EUID -eq 0 ]] || die "run with sudo: sudo bash $0"
[[ -n "$FRAPPE_HOME" ]] || die "user '$FRAPPE_USER' does not exist"
as_frappe "command -v bench >/dev/null" || die "bench is not installed for $FRAPPE_USER"
for cmd in git supervisorctl nginx ss mysql redis-server redis-cli node; do
	command -v "$cmd" >/dev/null || die "'$cmd' is missing (production should already have it)"
done
[[ "$DEMO_BENCH" != "$PROD_BENCH" ]] || die "DEMO_BENCH must not be the production bench"
[[ -d "$PROD_BENCH" ]] || warn "production bench not found at $PROD_BENCH (only used to copy its Python version and repo URL)"

PY_BIN="python3"
if [[ -x "$PROD_BENCH/env/bin/python" ]]; then
	PY_VER="$("$PROD_BENCH/env/bin/python" -c 'import sys; print(f"{sys.version_info[0]}.{sys.version_info[1]}")')"
	command -v "python$PY_VER" >/dev/null && PY_BIN="python$PY_VER"
fi
info "Python for the demo bench: $PY_BIN"

if [[ -z "$RNDSTORE_REPO" && -d "$PROD_BENCH/apps/rndstore_erp/.git" ]]; then
	RNDSTORE_REPO="$(readlink -f "$PROD_BENCH/apps/rndstore_erp")"
fi
[[ -n "$RNDSTORE_REPO" ]] || die "rndstore_erp not found in $PROD_BENCH/apps; set RNDSTORE_REPO to its git URL or folder"
# Never show a password or token that may be part of a git URL.
mask() { sed -E 's#(://)[^/@]+@#\1***@#' <<<"$1"; }
info "rndstore_erp from $(mask "$RNDSTORE_REPO")"
info "rnd_demo     from $(mask "$DEMO_REPO") ($DEMO_REPO_BRANCH)"

if [[ ! -d "$DEMO_BENCH" ]]; then
	for p in "$WEB_PORT" "$SOCKETIO_PORT" "$REDIS_QUEUE_PORT" "$REDIS_CACHE_PORT"; do
		port_free "$p" || die "port $p is in use; pick another, e.g. WEB_PORT=8002"
	done
fi

mem_mb=$(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo)
disk_gb=$(df -BG --output=avail "$FRAPPE_HOME" | tail -1 | tr -dc 0-9)
info "free memory ${mem_mb} MB, free disk ${disk_gb} GB"
(( mem_mb >= 1500 )) || warn "less than 1.5 GB memory free: the build step may be slow"
(( disk_gb >= 6 )) || die "need at least 6 GB free disk for a second bench"

server_ips=" $(hostname -I) "
server_ip=$(awk '{print $1}' <<<"$server_ips")
dns_ip=$(getent ahostsv4 "$DEMO_DOMAIN" | awk 'NR==1 {print $1}' || true)
if [[ -z "$dns_ip" ]]; then
	warn "$DEMO_DOMAIN does not resolve yet. Add an A record: demo -> this server's public IP"
	DNS_OK=0
elif [[ "$server_ips" != *" $dns_ip "* ]]; then
	warn "$DEMO_DOMAIN points to $dns_ip, this server is $server_ip"
	DNS_OK=0
else
	info "DNS ok: $DEMO_DOMAIN -> $server_ip"
	DNS_OK=1
fi

info "Repos reachable?"
as_frappe "git ls-remote --exit-code '$RNDSTORE_REPO' >/dev/null" || die "cannot read $(mask "$RNDSTORE_REPO") as $FRAPPE_USER"
as_frappe "git ls-remote --exit-code '$DEMO_REPO' >/dev/null" || die "cannot read $(mask "$DEMO_REPO") as $FRAPPE_USER"

# ------------------------------------------------------------------ passwords
SITE_DIR="$DEMO_BENCH/sites/$DEMO_DOMAIN"
SITE_OK="$SITE_DIR/.rnd_demo_site_ok"   # written only after the site was fully created
SITE_EXISTS=0; SITE_BROKEN=0
if [[ -f "$SITE_OK" ]]; then SITE_EXISTS=1
elif [[ -d "$SITE_DIR" ]]; then SITE_BROKEN=1
fi
if (( ! SITE_EXISTS )); then
	step "Passwords (typed here, never saved in the log)"
	ask_secret DB_ROOT_PW "MariaDB root password (the one production uses)" 1
	mysql -uroot -p"$DB_ROOT_PW" -e "select 1" >/dev/null 2>&1 || die "MariaDB root password is wrong"
	ask_secret ADMIN_PW "New Administrator password for the demo site (keep it private)" 10
fi
if [[ -z "${DEMO_PW:-}" ]]; then
	DEMO_PW="Demo@$(date +%Y)"
	info "Public demo login: $DEMO_USER / $DEMO_PW  (shown on the login page; set DEMO_PW=... to change)"
fi

# ------------------------------------------------------------------ 1. bench
step "Bench at $DEMO_BENCH"
if [[ -d "$DEMO_BENCH" ]]; then
	info "exists, skipped"
else
	logged as_frappe "cd '$FRAPPE_HOME' && bench init --frappe-branch '$FRAPPE_BRANCH' --python '$PY_BIN' --skip-redis-config-generation '$(basename "$DEMO_BENCH")'"
fi
in_bench "bench set-config -g -p webserver_port $WEB_PORT"
in_bench "bench set-config -g -p socketio_port $SOCKETIO_PORT"
in_bench "bench set-config -g redis_cache redis://127.0.0.1:$REDIS_CACHE_PORT"
in_bench "bench set-config -g redis_queue redis://127.0.0.1:$REDIS_QUEUE_PORT"
in_bench "bench set-config -g redis_socketio redis://127.0.0.1:$REDIS_QUEUE_PORT"
in_bench "bench set-config -g -p background_workers 1"
in_bench "bench set-config -g -p gunicorn_workers 2"
in_bench "bench set-config -g -p dns_multitenant 1"   # nginx matches by domain, no default_server
in_bench "bench setup redis" | tee -a "$LOG"

# The demo's own Redis (ports above). Supervisor runs it once step "Supervisor"
# is done; until then (and on a first install) start it here, for the build only.
TEMP_REDIS=0
redis_up() { redis-cli -p "$1" ping >/dev/null 2>&1; }
for conf in redis_queue:"$REDIS_QUEUE_PORT" redis_cache:"$REDIS_CACHE_PORT"; do
	name=${conf%%:*}; port=${conf##*:}
	if ! redis_up "$port"; then
		in_bench "redis-server config/$name.conf --daemonize yes" >/dev/null
		for _ in 1 2 3 4 5 6 7 8 9 10; do redis_up "$port" && break; sleep 1; done
		redis_up "$port" || die "the demo's Redis ($name, port $port) did not start, see $DEMO_BENCH/config/$name.conf"
		TEMP_REDIS=1
	fi
done
(( TEMP_REDIS )) && info "demo Redis started for the build (ports $REDIS_QUEUE_PORT, $REDIS_CACHE_PORT)"

# ------------------------------------------------------------------ 2. apps
step "Apps"
get_app() {  # get_app name "bench get-app args"
	if [[ -d "$DEMO_BENCH/apps/$1" ]]; then
		info "$1: present, pulling"
		in_bench "git -C apps/$1 pull --ff-only" | tee -a "$LOG" || warn "$1: pull failed, keeping current version"
	else
		logged in_bench "bench get-app --skip-assets $2"
	fi
}
get_app erpnext "--branch '$FRAPPE_BRANCH' erpnext"
get_app hrms "--branch '$FRAPPE_BRANCH' hrms"
get_app india_compliance "--branch '$FRAPPE_BRANCH' https://github.com/resilient-tech/india-compliance"
if [[ -d "$RNDSTORE_REPO" ]]; then
	# Copy from production's folder with plain git (bench would re-read the
	# GitHub address inside it and download from there instead).
	if [[ -d "$DEMO_BENCH/apps/rndstore_erp" ]]; then
		info "rndstore_erp: present, pulling from production's copy"
		in_bench "git -C apps/rndstore_erp pull -q --ff-only upstream" | tee -a "$LOG" || warn "rndstore_erp: pull failed, keeping current version"
	else
		in_bench "git clone -q --origin upstream '$RNDSTORE_REPO' apps/rndstore_erp"
		logged in_bench "./env/bin/python -m pip install -q -e apps/rndstore_erp"
	fi
	in_bench "grep -qx rndstore_erp sites/apps.txt || echo rndstore_erp >> sites/apps.txt"
else
	get_app rndstore_erp "'$RNDSTORE_REPO'"
fi
get_app rnd_demo "--branch '$DEMO_REPO_BRANCH' '$DEMO_REPO'"
logged in_bench "bench build"

# ------------------------------------------------------------------ 3. site
step "Site $DEMO_DOMAIN"
if (( SITE_EXISTS )); then
	info "exists, skipped"
else
	if (( SITE_BROKEN )); then
		# Left over from a run that stopped half way: remove only this demo site
		# (its own folder and its own database, named in its own site_config.json).
		warn "unfinished demo site from an earlier run found; removing it and starting the site again"
		DB_ROOT_PW="$DB_ROOT_PW" sudo -u "$FRAPPE_USER" -H --preserve-env=DB_ROOT_PW bash -lc \
			"cd '$DEMO_BENCH' && bench drop-site '$DEMO_DOMAIN' --db-root-username root --db-root-password \"\$DB_ROOT_PW\" --no-backup --force" 2>&1 \
			| grep -v -i password | tee -a "$LOG" || true
		[[ -d "$SITE_DIR" ]] && rm -rf "$SITE_DIR"
	fi
	# Passwords go through the environment, not the command line or the log.
	DB_ROOT_PW="$DB_ROOT_PW" ADMIN_PW="$ADMIN_PW" sudo -u "$FRAPPE_USER" -H --preserve-env=DB_ROOT_PW,ADMIN_PW bash -lc \
		"cd '$DEMO_BENCH' && bench new-site '$DEMO_DOMAIN' --db-root-username root --db-root-password \"\$DB_ROOT_PW\" --admin-password \"\$ADMIN_PW\" --install-app erpnext --install-app hrms --install-app india_compliance --install-app rndstore_erp --install-app rnd_demo" 2>&1 \
		| grep -v -i password | tee -a "$LOG"
	unset DB_ROOT_PW ADMIN_PW
	as_frappe "touch '$SITE_OK'"
fi
for app in erpnext hrms india_compliance rndstore_erp rnd_demo; do
	grep -q "^$app" <<<"$(in_bench "bench --site '$DEMO_DOMAIN' list-apps")" || logged in_bench "bench --site '$DEMO_DOMAIN' install-app $app"
done

DEMO_JSON=$(printf '{"user": "%s", "password": "%s", "reset_time": "%s"}' "$DEMO_USER" "$DEMO_PW" "$RESET_TIME")
in_bench "bench --site '$DEMO_DOMAIN' set-config --parse rnd_demo '$DEMO_JSON'"
in_bench "bench --site '$DEMO_DOMAIN' set-config mute_emails 1"
in_bench "bench --site '$DEMO_DOMAIN' set-config host_name 'https://$DEMO_DOMAIN'"
logged in_bench "bench --site '$DEMO_DOMAIN' migrate"

# ------------------------------------------------------------------ 4. data
GOLDEN="$DEMO_BENCH/golden"
step "Sample data and golden snapshot"
if [[ -s "$GOLDEN/database.sql.gz" ]]; then
	info "golden snapshot exists, skipped (delete $GOLDEN to rebuild it)"
else
	logged in_bench "bench --site '$DEMO_DOMAIN' execute rnd_demo.demo_data.base.run --kwargs \"{'company': '$DEMO_COMPANY', 'abbr': '$DEMO_ABBR'}\""
	grep -qi true <<<"$(in_bench "bench --site '$DEMO_DOMAIN' execute frappe.is_setup_complete")" || die "setup did not complete, see $LOG"
	tmp="$GOLDEN.tmp"
	rm -rf "$tmp"; as_frappe "mkdir -p '$tmp'"
	logged in_bench "bench --site '$DEMO_DOMAIN' backup --with-files --backup-path '$tmp'"
	# Frappe names them <time>-<site>-database.sql.gz, -files.tar and -private-files.tar.
	as_frappe "cd '$tmp' && for f in ./*-files.tar; do case \$f in *-private-files.tar) mv \"\$f\" private-files.tar ;; *) mv \"\$f\" files.tar ;; esac; done && mv ./*-database.sql.gz database.sql.gz && rm -f ./*site_config*.json"
	[[ -s "$tmp/database.sql.gz" ]] || die "golden snapshot was not written"
	as_frappe "rm -rf '$GOLDEN' && mv '$tmp' '$GOLDEN' && chmod 700 '$GOLDEN'"
	info "golden snapshot in $GOLDEN"
	logged in_bench "bench --site '$DEMO_DOMAIN' execute rnd_demo.demo_data.transactions.run"
fi
in_bench "bench --site '$DEMO_DOMAIN' enable-scheduler" | tee -a "$LOG"

# ------------------------------------------------------------------ 5. web server
step "Supervisor and nginx (separate files, production untouched)"
# --skip-supervisord: do not touch the system's supervisord.conf (production set it up already)
logged in_bench "bench setup supervisor --yes --skip-supervisord"
make_nginx_conf

SUP_LINK=/etc/supervisor/conf.d/demo-bench.conf
NGX_LINK=/etc/nginx/conf.d/demo-bench.conf
ln -sfn "$DEMO_BENCH/config/supervisor.conf" "$SUP_LINK"
ln -sfn "$DEMO_BENCH/config/nginx.conf" "$NGX_LINK"

if ! nginx_out=$(nginx -t 2>&1); then
	printf '%s\n' "$nginx_out" >>"$LOG"
	grep -E "emerg|\[error\]" <<<"$nginx_out" | sed 's/^/   nginx: /' | tee -a "$LOG" || true
	rm -f "$NGX_LINK"
	nginx -t >>"$LOG" 2>&1 || true
	die "nginx rejected the demo config; it was removed again, production is unchanged. Details: $LOG"
fi
systemctl reload nginx
# Stop the Redis started for the build (this run or an interrupted one), so
# supervisor can take its ports. Skipped once supervisor already runs it.
if ! grep -qE "^$(basename "$DEMO_BENCH")-redis.*RUNNING" <<<"$(supervisorctl status 2>/dev/null || true)"; then
	for port in "$REDIS_QUEUE_PORT" "$REDIS_CACHE_PORT"; do redis-cli -p "$port" shutdown >/dev/null 2>&1 || true; done
	sleep 2
fi
supervisorctl reread | tee -a "$LOG"
supervisorctl update | tee -a "$LOG"
sleep 5
supervisorctl status | grep -E "^$(basename "$DEMO_BENCH")" | tee -a "$LOG" || warn "demo programs not listed by supervisor"

code=$(curl -s -o /dev/null -w '%{http_code}' -H "Host: $DEMO_DOMAIN" "http://127.0.0.1/" || true)
[[ "$code" == "200" ]] && info "http://$DEMO_DOMAIN answers 200" || warn "http://$DEMO_DOMAIN answered $code (check $LOG)"

# ------------------------------------------------------------------ 6. https
step "HTTPS"
if [[ "$WITH_SSL" != "1" ]]; then
	info "skipped (WITH_SSL=0)"
elif (( ! DNS_OK )); then
	warn "skipped: DNS is not ready. When it is, run: sudo certbot --nginx -d $DEMO_DOMAIN"
elif ! command -v certbot >/dev/null; then
	warn "certbot not installed. Run: sudo apt install certbot python3-certbot-nginx && sudo certbot --nginx -d $DEMO_DOMAIN"
else
	# certonly: certbot gets the certificate but edits no nginx file. Bench then
	# writes the https block itself, so a later `bench setup nginx` keeps https.
	args=(certonly --nginx -d "$DEMO_DOMAIN" --non-interactive --agree-tos --keep-until-expiring)
	if [[ -n "$CERTBOT_EMAIL" ]]; then args+=(-m "$CERTBOT_EMAIL"); else args+=(--register-unsafely-without-email); fi
	if certbot "${args[@]}" 2>&1 | tee -a "$LOG"; then
		live="/etc/letsencrypt/live/$DEMO_DOMAIN"
		in_bench "bench --site '$DEMO_DOMAIN' set-config ssl_certificate '$live/fullchain.pem'"
		in_bench "bench --site '$DEMO_DOMAIN' set-config ssl_certificate_key '$live/privkey.pem'"
		cp -a "$DEMO_BENCH/config/nginx.conf" "$DEMO_BENCH/config/nginx.conf.http-only"
		make_nginx_conf
		if nginx -t >>"$LOG" 2>&1; then
			systemctl reload nginx
			info "https on"
		else
			cp -a "$DEMO_BENCH/config/nginx.conf.http-only" "$DEMO_BENCH/config/nginx.conf"
			nginx -t >>"$LOG" 2>&1 && systemctl reload nginx
			warn "https config was rejected by nginx; went back to http. Details: $LOG"
		fi
	else
		warn "certbot failed, the demo still works on http"
	fi
fi

# ------------------------------------------------------------------ 7. nightly reset
step "Nightly reset at $RESET_TIME"
hh=${RESET_TIME%%:*}; mm=${RESET_TIME##*:}
cat >/etc/cron.d/rnd-demo-reset <<EOF
# Reset the public demo to its golden snapshot every night (installed by rnd_demo/scripts/install.sh)
SHELL=/bin/bash
$((10#$mm)) $((10#$hh)) * * * $FRAPPE_USER BENCH_DIR='$DEMO_BENCH' SITE='$DEMO_DOMAIN' bash '$DEMO_BENCH/apps/rnd_demo/scripts/reset_demo.sh' >> '$DEMO_BENCH/logs/reset.log' 2>&1
EOF
chmod 644 /etc/cron.d/rnd-demo-reset
info "cron: /etc/cron.d/rnd-demo-reset (log: $DEMO_BENCH/logs/reset.log)"

# ------------------------------------------------------------------ done
scheme=http; [[ -f "/etc/letsencrypt/live/$DEMO_DOMAIN/fullchain.pem" ]] && scheme=https
cat <<EOF | tee -a "$LOG"

${c_ok}Demo is ready.${c_off}
   Front page : $scheme://$DEMO_DOMAIN
   Demo login : $DEMO_USER / $DEMO_PW   (public, shown on the login page)
   Admin login: Administrator / the password you typed (keep it private)
   Reset now  : sudo -u $FRAPPE_USER bash $DEMO_BENCH/apps/rnd_demo/scripts/reset_demo.sh
   Log        : $LOG
EOF
