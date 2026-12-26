#!/usr/bin/env bash
# One command: pull the demo from GitHub and set everything up.
#
#   curl -fsSL https://raw.githubusercontent.com/YASH-eth63/demo-erp/main/setup.sh -o setup.sh
#   sudo bash setup.sh
#
# 1. Checks that the server can read demo-erp. The repo is public, so this
#    needs nothing; if DEMO_REPO is an SSH address (git@...), it makes sure
#    the frappe user has a key GitHub accepts and shows it if not.
# 2. Gets the code. Everything lives in ONE folder, like production's
#    ~/frappe-bench:  ~/demo-bench   (the demo app is ~/demo-bench/apps/rnd_demo,
#    the folder you work in). Before the bench exists, a temporary copy is used
#    and removed afterwards, so nothing is left lying around in the home folder.
# 3. Runs scripts/install.sh from it.
#
# Later runs (update / finish an interrupted install):
#   sudo bash ~/demo-bench/apps/rnd_demo/setup.sh
#
# Any setting of install.sh can be given here too, for example
#   sudo DEMO_DOMAIN=demo.rndstore.in DEMO_PW='Try@2026' bash setup.sh

set -Eeuo pipefail

FRAPPE_USER="${FRAPPE_USER:-frappe}"
DEMO_REPO="${DEMO_REPO:-https://github.com/YASH-eth63/demo-erp.git}"
DEMO_REPO_BRANCH="${DEMO_REPO_BRANCH:-main}"
FRAPPE_HOME="$(getent passwd "$FRAPPE_USER" | cut -d: -f6 || true)"
DEMO_BENCH="${DEMO_BENCH:-$FRAPPE_HOME/demo-bench}"
APP_DIR="$DEMO_BENCH/apps/rnd_demo"
OLD_SRC="$FRAPPE_HOME/demo-erp-src"   # used by earlier versions of this script

say() { printf '\n\e[32m== %s\e[0m\n' "$*"; }
die() { printf '\n\e[31mERROR: %s\e[0m\n' "$*" >&2; exit 1; }

[[ $EUID -eq 0 ]] || die "run with sudo: sudo bash $0"
[[ -n "$FRAPPE_HOME" ]] || die "user '$FRAPPE_USER' does not exist"
command -v git >/dev/null || die "git is missing"

as_frappe() { sudo -u "$FRAPPE_USER" -H bash -lc "$1"; }

# ------------------------------------------------------------------ 1. GitHub access
say "GitHub access for $FRAPPE_USER"
if [[ "$DEMO_REPO" == git@* ]]; then
	command -v ssh-keygen >/dev/null || die "ssh is missing: sudo apt install openssh-client"
	as_frappe "mkdir -p ~/.ssh && chmod 700 ~/.ssh && touch ~/.ssh/known_hosts && (ssh-keygen -F github.com >/dev/null || ssh-keyscan -t ed25519 github.com >> ~/.ssh/known_hosts 2>/dev/null)"
fi

can_read() { as_frappe "GIT_SSH_COMMAND='ssh -o BatchMode=yes' git ls-remote --exit-code '$DEMO_REPO' >/dev/null 2>&1"; }

if ! can_read && [[ "$DEMO_REPO" != git@* ]]; then
	die "cannot read $DEMO_REPO (check the address, and that the server can reach github.com)"
fi
if ! can_read; then
	key=$(as_frappe 'ls ~/.ssh/id_ed25519.pub ~/.ssh/id_rsa.pub 2>/dev/null | head -1' || true)
	if [[ -z "$key" ]]; then
		as_frappe "ssh-keygen -t ed25519 -N '' -C 'demo-erp deploy key' -f ~/.ssh/id_ed25519 >/dev/null"
		key="$FRAPPE_HOME/.ssh/id_ed25519.pub"
	fi
	cat <<EOF

   The server cannot read the repo yet. Add this key on GitHub:
   github.com/YASH-eth63/demo-erp -> Settings -> Deploy keys -> Add deploy key
   (title: vps, leave "Allow write access" off), then come back here.

$(cat "$key")

EOF
	until can_read; do
		read -rp "   Press Enter after adding the key (Ctrl+C to stop) " _ </dev/tty
		can_read || echo "   Still no access. Check the key and the repo name."
	done
fi
echo "   ok: $DEMO_REPO"

# ------------------------------------------------------------------ 2. get the code
TMP_SRC=""
if [[ -d "$APP_DIR/.git" ]]; then
	SRC="$APP_DIR"
	say "Code in $SRC"
	if [[ -n "$(as_frappe "git -C '$SRC' status --porcelain --untracked-files=no")" ]]; then
		echo "   You have unsaved changes here, so it is not updated from GitHub (they are kept)."
	else
		as_frappe "git -C '$SRC' pull -q --ff-only" || echo "   Could not update from GitHub, using the current version."
	fi
else
	TMP_SRC="$(as_frappe "mktemp -d")"
	SRC="$TMP_SRC/demo-erp"
	say "Code (temporary copy until $DEMO_BENCH exists)"
	as_frappe "git clone -q --depth 1 --branch '$DEMO_REPO_BRANCH' '$DEMO_REPO' '$SRC'"
fi
echo "   version: $(as_frappe "git -C '$SRC' log -1 --format='%h %s'")"

# The loose copy made by earlier versions: remove it if it is an untouched clone.
if [[ -d "$OLD_SRC/.git" ]] && [[ -z "$(as_frappe "git -C '$OLD_SRC' status --porcelain")" ]] \
	&& [[ "$(as_frappe "git -C '$OLD_SRC' remote get-url origin" 2>/dev/null || true)" == *demo-erp* ]]; then
	rm -rf "$OLD_SRC" && echo "   removed the old loose copy $OLD_SRC (everything is in $DEMO_BENCH now)"
fi

# ------------------------------------------------------------------ 3. install
say "Installing (this calls scripts/install.sh)"
export DEMO_REPO DEMO_REPO_BRANCH FRAPPE_USER DEMO_BENCH
status=0
bash "$SRC/scripts/install.sh" || status=$?
[[ -n "$TMP_SRC" ]] && rm -rf "$TMP_SRC"
if (( status == 0 )); then
	printf '\n   Everything is in %s; the demo app (where you work) is %s\n' "$DEMO_BENCH" "$APP_DIR"
	printf '   Run again later with:  sudo bash %s/setup.sh\n' "$APP_DIR"
fi
exit "$status"
