#!/usr/bin/env bash
# Deploys the current working tree to the Contabo VPS and (re)starts domusgrex.ltd. From the repo root in Git Bash:
#   bash scripts/deploy-vps.sh             (runs the test suite on the server first; SKIP_TESTS=1 to skip)
# Secrets live only on the server in /opt/domusgrex/deploy/.env, generated on first deploy.
# GitHub Actions runs this same script (.github/workflows/deploy.yml) on every push to main.
set -euo pipefail
VPS_IP="${VPS_IP:-77.216.170.17}"
KEY="${VPS_KEY:-$HOME/.ssh/grexplayz_vps}"
SSH=(ssh -i "$KEY" -o StrictHostKeyChecking=accept-new "root@$VPS_IP")

# The commit that goes live; "dirty" if the tree has local changes.
DEPLOYED_SHA="$(git rev-parse HEAD 2>/dev/null || echo unknown)"
if [ -n "$(git status --porcelain 2>/dev/null)" ]; then DEPLOYED_SHA=dirty; fi

echo "→ packing source"
TMP="$(mktemp -d)"
tar --exclude=node_modules --exclude=frontend/dist --exclude=.venv --exclude=__pycache__ --exclude=.pytest_cache --exclude=.workshop \
    --exclude=.git --exclude=plans --exclude=memory --exclude=test_reports --exclude='.env*' --exclude=deploy/backups \
    -czf "$TMP/src.tgz" .
scp -q -i "$KEY" -o StrictHostKeyChecking=accept-new "$TMP/src.tgz" "root@$VPS_IP:/tmp/domusgrex-src.tgz"
rm -rf "$TMP"

echo "→ testing, building and starting on the server"
"${SSH[@]}" DEPLOYED_SHA="$DEPLOYED_SHA" SKIP_TESTS="${SKIP_TESTS:-0}" TEST_ONLY="${TEST_ONLY:-0}" 'bash -s' <<'REMOTE'
set -euo pipefail
mkdir -p /opt/domusgrex/deploy /opt/caddy-sites
STAGE=$(mktemp -d)
tar -xzf /tmp/domusgrex-src.tgz -C "$STAGE"
rm /tmp/domusgrex-src.tgz

if [ "$SKIP_TESTS" != "1" ]; then
  echo "  running tests"
  docker build -q -t domusgrex:test "$STAGE" >/dev/null
  docker network create domusgrex-test >/dev/null 2>&1 || true
  docker rm -f domusgrex-testdb >/dev/null 2>&1 || true
  docker run -d --rm --name domusgrex-testdb --network domusgrex-test -e POSTGRES_PASSWORD=test -e POSTGRES_DB=test postgres:17-alpine >/dev/null
  until docker exec domusgrex-testdb pg_isready -U postgres -d test >/dev/null 2>&1; do sleep 1; done
  sleep 2
  set +e
  docker run --rm --network domusgrex-test -e TEST_DATABASE_URL=postgresql+psycopg2://postgres:test@domusgrex-testdb:5432/test \
    domusgrex:test python -m pytest -q -p no:cacheprovider -W ignore::DeprecationWarning tests
  [ $? -eq 0 ] && docker run --rm --network domusgrex-test -e DATABASE_URL=postgresql+psycopg2://postgres:test@domusgrex-testdb:5432/test \
    domusgrex:test python -m backend.provision init-schema
  status=$?
  set -e
  docker rm -f domusgrex-testdb >/dev/null; docker network rm domusgrex-test >/dev/null; docker rmi domusgrex:test >/dev/null
  if [ $status -ne 0 ]; then echo "  ✗ tests failed: nothing deployed"; rm -rf "$STAGE"; exit 1; fi
  if [ "$TEST_ONLY" = "1" ]; then rm -rf "$STAGE"; echo "  tests passed (TEST_ONLY: not deployed)"; exit 0; fi
fi

cd /opt/domusgrex
find . -mindepth 1 -maxdepth 1 ! -name deploy -exec rm -rf {} +
# keep the server-only files in deploy/ (.env, backups, DEPLOYED_SHA), refresh the rest
cp -a "$STAGE"/. /opt/domusgrex/
rm -rf "$STAGE"
cd deploy
if [ ! -f .env ]; then
  umask 077
  {
    echo "POSTGRES_PASSWORD=$(openssl rand -hex 24)"
    echo "SITE_URL=https://domusgrex.ltd"
  } > .env
  echo "  created deploy/.env with fresh secrets"
fi
docker network inspect edge >/dev/null 2>&1 || docker network create edge >/dev/null
docker compose build -q app
docker compose up -d --remove-orphans
docker image prune -f >/dev/null

# Serve domusgrex.ltd through the shared Caddy only once DNS points here (avoids failed certificate orders).
if getent ahostsv4 domusgrex.ltd | grep -q '^77\.216\.170\.17 '; then
  if ! cmp -s domusgrex.caddy /opt/caddy-sites/domusgrex.caddy; then
    cp domusgrex.caddy /opt/caddy-sites/domusgrex.caddy
    # The shared (grexplayz) Caddy runs from /etc/caddy/conf/Caddyfile. /etc/caddy/Caddyfile is the
    # image default: reloading that drops HTTPS for every site on the box. Validate before reloading.
    CONF="--config /etc/caddy/conf/Caddyfile --adapter caddyfile"
    if docker exec deploy-caddy-1 caddy validate $CONF >/dev/null 2>&1; then
      docker exec deploy-caddy-1 caddy reload $CONF
      echo "  Caddy now serves domusgrex.ltd"
    else
      rm -f /opt/caddy-sites/domusgrex.caddy
      echo "  ✗ Caddy rejected domusgrex.caddy: removed it, other sites untouched"; exit 1
    fi
  fi
else
  echo "  domusgrex.ltd DNS does not point here yet: Caddy site not enabled (staging on 127.0.0.1:8094)"
fi
ok=0
for i in $(seq 1 45); do
  if curl -fsS http://127.0.0.1:8094/api/health >/dev/null 2>&1; then ok=1; break; fi; sleep 2
done
docker compose ps --format '{{.Name}}\t{{.Status}}'
[ "$ok" = 1 ] || { echo "  ✗ app did not become healthy"; docker compose logs --tail 60 app; exit 1; }
curl -fsS http://127.0.0.1:8094/api/health && echo
echo "$DEPLOYED_SHA" > /opt/domusgrex/deploy/DEPLOYED_SHA
REMOTE
echo "✓ deployed (staging check: ssh -i ~/.ssh/grexplayz_vps -L 8094:127.0.0.1:8094 root@$VPS_IP, then http://localhost:8094)"
