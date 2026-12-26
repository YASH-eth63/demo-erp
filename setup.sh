#!/usr/bin/env bash
# One command: pull the demo from GitHub and set everything up.
#
#   curl -fsSL https://raw.githubusercontent.com/YASH-eth63/demo-erp/main/setup.sh -o setup.sh
#   sudo bash setup.sh
#
# 1. Checks that the server can read demo-erp. The repo is public, so this
#    needs nothing; if DEMO_REPO is an SSH address (git@...), it makes sure
#    the frappe user has a key GitHub accepts and shows it if not.
# 2. Clones demo-erp, or pulls the latest version if it is already there.
# 3. Runs scripts/install.sh from it (separate demo bench next to production).
#
# Any setting of install.sh can be given here too, for example
#   sudo DEMO_DOMAIN=demo.rndstore.in DEMO_PW='Try@2026' bash setup.sh

set -Eeuo pipefail

FRAPPE_USER="${FRAPPE_USER:-frappe}"
DEMO_REPO="${DEMO_REPO:-https://github.com/YASH-eth63/demo-erp.git}"
DEMO_REPO_BRANCH="${DEMO_REPO_BRANCH:-main}"
FRAPPE_HOME="$(getent passwd "$FRAPPE_USER" | cut -d: -f6 || true)"
SRC="${SRC:-$FRAPPE_HOME/demo-erp-src}"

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
say "Code in $SRC"
if [[ -d "$SRC/.git" ]]; then
	as_frappe "git -C '$SRC' fetch origin '$DEMO_REPO_BRANCH' && git -C '$SRC' checkout -q '$DEMO_REPO_BRANCH' && git -C '$SRC' reset -q --hard 'origin/$DEMO_REPO_BRANCH'"
else
	as_frappe "git clone -q --branch '$DEMO_REPO_BRANCH' '$DEMO_REPO' '$SRC'"
fi
echo "   version: $(as_frappe "git -C '$SRC' log -1 --format='%h %s'")"

# ------------------------------------------------------------------ 3. install
say "Installing (this calls scripts/install.sh)"
export DEMO_REPO DEMO_REPO_BRANCH FRAPPE_USER
exec bash "$SRC/scripts/install.sh"
