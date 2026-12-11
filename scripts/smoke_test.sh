#!/usr/bin/env bash
# Füsttesztek a telepített alkalmazáson. Használat: ./smoke_test.sh http://localhost:8080
set -euo pipefail
BASE_URL="${1:-http://localhost:8080}"

echo "Várakozás az alkalmazás indulására..."
for i in $(seq 1 30); do
  if curl -fsS "$BASE_URL/health" >/dev/null 2>&1; then break; fi
  sleep 1
  if [ "$i" -eq 30 ]; then echo "HIBA: az alkalmazás nem indult el"; exit 1; fi
done

echo "1) /health"
curl -fsS "$BASE_URL/health" | grep -q '"status":"ok"'

echo "2) /api/version"
curl -fsS "$BASE_URL/api/version"; echo

echo "3) üzleti funkció: /api/quote"
RESP=$(curl -fsS -X POST "$BASE_URL/api/quote" \
  -H 'Content-Type: application/json' \
  -d '{"items":[{"unit_price":10000,"quantity":2}]}')
echo "$RESP"
echo "$RESP" | grep -q '"gross":25400'

echo "4) hibás bemenet 400-at ad"
CODE=$(curl -s -o /dev/null -w '%{http_code}' -X POST "$BASE_URL/api/quote" \
  -H 'Content-Type: application/json' -d '{"items":[]}')
[ "$CODE" = "400" ]

echo "SIKERES: minden füstteszt lefutott."
