#!/bin/sh
# Maakt een backup naar twee plaatsen: lokaal en Backblaze B2.
set -eu
[ -f /etc/backup.env ] && . /etc/backup.env

echo "=== Backup gestart: $(date) ==="

# 1. Databases veilig kopiëren (een database kopiëren terwijl ze draait kan een kapot bestand geven)
rm -rf /dumps && mkdir -p /dumps

echo "Dump van de Linkding-database (Postgres)..."
PGPASSWORD="$LINKDING_DB_PASSWORD" pg_dump -h linkding-db -U linkding -d linkding --no-owner > /dumps/linkding.sql

for db in /volumes/deadlines/deadlines.db /volumes/authelia/db.sqlite3 /volumes/grafana/grafana.db; do
  if [ -f "$db" ]; then
    naam=$(echo "$db" | cut -d/ -f3)
    echo "Kopie van SQLite-database $naam..."
    sqlite3 "$db" ".backup /dumps/$naam.sqlite3"
  fi
done

# 2. Naar beide repositories sturen
for repo in "$RESTIC_REPO_LOCAL" "$RESTIC_REPO_B2"; do
  echo "--- Repository: $repo ---"

  # de eerste keer bestaat de repository nog niet: dan aanmaken
  if ! restic -r "$repo" cat config > /dev/null 2>&1; then
    echo "Repository bestaat nog niet, wordt aangemaakt..."
    restic -r "$repo" init
  fi

  # niet nodig in de backup:
  # - plugins van Grafana: worden bij het opstarten opnieuw gedownload
  # - de "live" databasebestanden: daarvan zit al een veilige kopie in /dumps
  restic -r "$repo" backup /dumps /volumes /config --tag selfhosted \
    --exclude /volumes/grafana/plugins \
    --exclude '/volumes/*/*.db' --exclude '/volumes/*/*.db-*' \
    --exclude '/volumes/*/*.sqlite3' --exclude '/volumes/*/*.sqlite3-*'

  # oude backups opruimen: 7 dagelijkse, 4 wekelijkse en 6 maandelijkse bijhouden
  restic -r "$repo" forget --tag selfhosted --keep-daily 7 --keep-weekly 4 --keep-monthly 6 --prune
done

echo "=== Backup klaar: $(date) ==="
