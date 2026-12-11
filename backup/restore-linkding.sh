#!/bin/sh
# Zet de Linkding-database terug uit de laatste backup.
# Stop eerst Linkding:  docker compose stop linkding
# Gebruik: restore-linkding.sh [local|b2]
set -eu
[ -f /etc/backup.env ] && . /etc/backup.env

case "${1:-local}" in
  local) repo="$RESTIC_REPO_LOCAL" ;;
  b2)    repo="$RESTIC_REPO_B2" ;;
  *)     echo "Gebruik: restore-linkding.sh [local|b2]"; exit 1 ;;
esac

rm -rf /tmp/herstel && mkdir -p /tmp/herstel
restic -r "$repo" restore latest --include /dumps/linkding.sql --target /tmp/herstel

export PGPASSWORD="$LINKDING_DB_PASSWORD"
echo "Database leegmaken en opnieuw aanmaken..."
psql -h linkding-db -U linkding -d postgres -v ON_ERROR_STOP=1 \
  -c "DROP DATABASE IF EXISTS linkding WITH (FORCE);" \
  -c "CREATE DATABASE linkding OWNER linkding;"

echo "Backup terugzetten..."
psql -h linkding-db -U linkding -d linkding -v ON_ERROR_STOP=1 -q -f /tmp/herstel/dumps/linkding.sql

echo "Klaar. Start Linkding opnieuw:  docker compose start linkding"
