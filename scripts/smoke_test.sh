#!/usr/bin/env bash
set -euo pipefail
BASE_URL="${1:-http://172.25.4.155}"
ADMIN_USER="${ADMIN_USERNAME:-admin}"
ADMIN_PASS="${ADMIN_PASSWORD:-admin2026}"

echo "[smoke] health"
curl -fsS "$BASE_URL/health" >/dev/null

echo "[smoke] login"
TOKEN=$(curl -fsS "$BASE_URL/api/auth/login" -H 'Content-Type: application/x-www-form-urlencoded' -d "username=$ADMIN_USER&password=$ADMIN_PASS" | python3 -c 'import sys,json; print(json.load(sys.stdin)["access_token"])')

echo "[smoke] next-number"
curl -fsS "$BASE_URL/api/informes/next-number" -H "Authorization: Bearer $TOKEN" >/dev/null

echo "[smoke] informes"
curl -fsS "$BASE_URL/api/informes" -H "Authorization: Bearer $TOKEN" >/dev/null

echo "[smoke] OK"
