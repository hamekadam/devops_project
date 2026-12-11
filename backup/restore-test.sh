#!/bin/sh
# Zet de laatste backup terug in /restore, om te controleren wat erin zit.
# Gebruik: restore-test.sh [local|b2]
set -eu
[ -f /etc/backup.env ] && . /etc/backup.env

case "${1:-local}" in
  local) repo="$RESTIC_REPO_LOCAL" ;;
  b2)    repo="$RESTIC_REPO_B2" ;;
  *)     echo "Gebruik: restore-test.sh [local|b2]"; exit 1 ;;
esac

echo "Snapshots in $repo:"
restic -r "$repo" snapshots

rm -rf /restore/*
restic -r "$repo" restore latest --target /restore
echo "Teruggezet in de map restore-test/ van het project:"
find /restore -maxdepth 3 | head -50
