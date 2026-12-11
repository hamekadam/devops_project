#!/bin/sh
# Zet de planning klaar en start cron.
set -eu

: "${BACKUP_CRON:=0 21 * * *}"

# cron start taken zonder de omgevingsvariabelen van de container: daarom bewaren we ze in een bestand
export -p > /etc/backup.env
chmod 600 /etc/backup.env

echo "$BACKUP_CRON /scripts/backup.sh >> /proc/1/fd/1 2>&1" > /etc/crontabs/root
echo "Backups gepland: $BACKUP_CRON (tijdzone ${TZ:-UTC})"

# cron op de voorgrond, zodat de container blijft draaien en de logs in Docker komen
exec crond -f -l 2
