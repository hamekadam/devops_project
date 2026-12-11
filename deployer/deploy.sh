#!/bin/sh
# Kijkt om de zoveel minuten of er een nieuwe image van de deadline-app op ghcr.io staat.
# Is er een nieuwe, dan wordt de container met de nieuwe versie herstart.
# Zo moet GitHub niet bij de laptop kunnen: de laptop haalt de nieuwe versie zelf op ("pull").
set -u

INTERVAL="${DEPLOY_INTERVAL:-300}"
COMPOSE="docker compose --project-directory /project"

echo "Deployer gestart: controleert elke $INTERVAL seconden op een nieuwe versie van deadlines"

while true; do
  if $COMPOSE pull --quiet deadlines; then
    # up -d herstart de container alleen als de image veranderd is
    $COMPOSE up -d --no-deps deadlines 2>&1 | grep -v "Running" || true
  else
    echo "$(date): ophalen van de image mislukt, volgende poging over $INTERVAL seconden"
  fi
  sleep "$INTERVAL"
done
