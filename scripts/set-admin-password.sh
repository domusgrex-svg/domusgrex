#!/usr/bin/env bash
# Creates or resets the admin sign-in for https://domusgrex.ltd/admin. From the repo root in Git Bash:
#   bash scripts/set-admin-password.sh
# Asks for the admin email and a new password (hidden, 12+ characters, typed twice). The password goes to the
# server over SSH stdin only: it is never written to disk or shown. Setting it signs out that admin's other sessions.
set -euo pipefail
VPS_IP="${VPS_IP:-77.216.170.17}"
KEY="${VPS_KEY:-$HOME/.ssh/grexplayz_vps}"
read -r -p "Admin email [domusgrex@gmail.com]: " EMAIL; EMAIL="${EMAIL:-domusgrex@gmail.com}"
read -r -s -p "New password (12+ characters): " PW1; echo
read -r -s -p "Same password again: " PW2; echo
[ "$PW1" = "$PW2" ] || { echo "The two passwords differ. Nothing changed." >&2; exit 1; }
[ "${#PW1}" -ge 12 ] || { echo "Use at least 12 characters. Nothing changed." >&2; exit 1; }
printf '%s\n' "$PW1" | ssh -i "$KEY" "root@$VPS_IP" \
  "cd /opt/domusgrex/deploy && docker compose exec -T app python -m backend.provision set-password --email '$EMAIL'"
echo "✓ Done. Sign in at https://domusgrex.ltd/admin/login as $EMAIL"
