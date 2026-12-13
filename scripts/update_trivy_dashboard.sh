
#!/bin/bash

set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."

REPO="fati-source/DevSecOps-PFA"
TEMP_DIR=$(mktemp -d)

cleanup() {
    rm -rf "$TEMP_DIR"
}
trap cleanup EXIT

echo "===================================="
echo "   SECUREFLOW - MISE A JOUR TRIVY"
echo "===================================="

echo "[1/5] Recherche du dernier pipeline réussi..."

RUN_IDS=$(gh run list \
    --repo "$REPO" \
    --branch main \
    --status success \
    --limit 10 \
    --json databaseId \
    --jq '.[].databaseId')

if [ -z "$RUN_IDS" ]; then
    echo "Erreur : aucun pipeline réussi trouvé."
    exit 1
fi

echo "[2/5] Téléchargement du rapport Trivy..."

REPORT_FOUND=false

for RUN_ID in $RUN_IDS; do
    RUN_DIR="$TEMP_DIR/$RUN_ID"
    mkdir -p "$RUN_DIR"

    if gh run download "$RUN_ID" \
        --repo "$REPO" \
        --name trivy-vulnerability-report \
        --dir "$RUN_DIR" 2>/dev/null; then

        REPORT=$(find "$RUN_DIR" -type f -name "trivy-report.json" -print -quit)

        if [ -n "$REPORT" ]; then
            echo "Rapport trouvé : $RUN_ID"
            REPORT_FOUND=true
            break
        fi
    fi
done

if [ "$REPORT_FOUND" = false ]; then
    echo "Erreur : aucun rapport Trivy trouvé."
    exit 1
fi

echo "[3/5] Vérification et mise à jour du rapport..."

python -m json.tool "$REPORT" > /dev/null

cp "$REPORT" trivy-current.json.tmp
mv trivy-current.json.tmp trivy-current.json

echo "[4/5] Enregistrement des résultats dans SQLite..."

if [ ! -f .env ]; then
    echo "Erreur : fichier .env introuvable."
    exit 1
fi

set -a
source .env
set +a

if [ -z "${API_TOKEN:-}" ]; then
    echo "Erreur : API_TOKEN absent du fichier .env."
    exit 1
fi

SCAN_JSON=$(python - "$REPORT" <<'PY'
import json
import sys

with open(sys.argv[1], encoding="utf-8") as file:
    report = json.load(file)

severities = ["CRITICAL", "HIGH", "MEDIUM", "LOW", "UNKNOWN"]
counts = {severity: 0 for severity in severities}

for result in report.get("Results", []) or []:
    for vulnerability in result.get("Vulnerabilities", []) or []:
        severity = vulnerability.get("Severity", "UNKNOWN").upper()

        if severity not in counts:
            severity = "UNKNOWN"

        counts[severity] += 1

print(json.dumps(counts))
PY
)

curl --fail --silent --show-error \
    -X POST http://localhost:5001/api/scans \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $API_TOKEN" \
    -d "$SCAN_JSON"

echo
echo "Résultats enregistrés dans SQLite."

echo "[5/5] Reconstruction du dashboard Docker..."

docker compose -f docker-compose.staging.yml up -d --build

echo "===================================="
echo "   MISE A JOUR TERMINEE !"
echo "   Dashboard : http://localhost:5001/dashboard"
echo "===================================="
