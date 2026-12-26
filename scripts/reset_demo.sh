#!/usr/bin/env bash
# Nightly reset of the demo site to its golden snapshot, then fresh sample
# activity dated around today.
#
# Runs as the frappe user (cron entry written by install.sh):
#   bash /home/frappe/demo-bench/apps/rnd_demo/scripts/reset_demo.sh
#
# The snapshot is loaded through the site's own database user
# (bench --site SITE mariadb), so no MariaDB root password is stored anywhere.
# Every table in a Frappe backup starts with DROP TABLE IF EXISTS, so loading
# it replaces whatever visitors changed.

set -Eeuo pipefail

BENCH_DIR="${BENCH_DIR:-/home/frappe/demo-bench}"
SITE="${SITE:-demo.rndstore.in}"
GOLDEN_DIR="${GOLDEN_DIR:-$BENCH_DIR/golden}"
BENCH_CMD="${BENCH_CMD:-bench}"
LOCK="${LOCK:-/tmp/rnd-demo-reset.lock}"

export PATH="$HOME/.local/bin:/usr/local/bin:$PATH"

log() { printf '%s  %s\n' "$(date '+%F %T')" "$*"; }
die() { log "ERROR: $*"; exit 1; }

exec 9>"$LOCK"
flock -n 9 || die "another reset is running"

cd "$BENCH_DIR" || die "no bench at $BENCH_DIR"
[[ -d "sites/$SITE" ]] || die "no site $SITE in $BENCH_DIR"

DB="$GOLDEN_DIR/database.sql.gz"
PUB="$GOLDEN_DIR/files.tar"
PRIV="$GOLDEN_DIR/private-files.tar"
[[ -s "$DB" ]] || die "golden snapshot missing: $DB"
gzip -t "$DB" || die "golden snapshot is damaged: $DB"

b() { "$BENCH_CMD" --site "$SITE" "$@"; }

log "reset of $SITE started"
b set-maintenance-mode on >/dev/null

restore() {
	log "loading database snapshot"
	gunzip -c "$DB" | b mariadb

	log "restoring files"
	rm -rf "sites/$SITE/public/files" "sites/$SITE/private/files"
	mkdir -p "sites/$SITE/public/files" "sites/$SITE/private/files"
	[[ -s "$PUB" ]] && tar -xf "$PUB" -C sites
	[[ -s "$PRIV" ]] && tar -xf "$PRIV" -C sites

	log "making today's sample activity"
	b execute rnd_demo.demo_data.transactions.run
}

if ! restore; then
	b set-maintenance-mode off >/dev/null || true
	die "reset failed; the site may hold a partial reset, run this script again"
fi

b clear-cache
b clear-website-cache
b set-maintenance-mode off >/dev/null
log "reset of $SITE done"
