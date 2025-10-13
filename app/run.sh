#!/usr/bin/env bash
set -euo pipefail

echo "[1/2] Conversion → MongoDB"
python /app/conversion_mongodb.py

echo "[2/2] Sécurisation de la base"
python /app/securisation.py

echo "✅ Terminé"

