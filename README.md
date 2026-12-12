# Self-hosted setup

Projectopdracht DevOps, AP Hogeschool. Self-hosted omgeving met Docker Compose, draait op mijn eigen laptop (Windows, Docker Desktop).

## Hoe het verkeer loopt

```
internet → Tailscale Funnel (HTTPS) → laptop → Traefik (127.0.0.1:80) → dienst
```

- **Tailscale Funnel** maakt de laptop publiek bereikbaar op `https://hamekadam.tailc2c108.ts.net`, zonder poorten open te zetten op de router. Tailscale regelt het HTTPS-certificaat.
- **Traefik** luistert alleen op `127.0.0.1`, dus niemand op het lokale netwerk kan er rechtstreeks aan. Traefik verdeelt het verkeer over de diensten op basis van het pad.

## Eerste keer: geheimen en gebruikers

Geheimen en wachtwoorden staan niet in Git. Op een nieuwe machine maak je ze zelf aan.

1. Vier willekeurige geheimen (Authelia en restic), elk in een eigen bestand in `secrets/`:

       mkdir secrets
       foreach ($n in "authelia_jwt_secret","authelia_session_secret","authelia_storage_key","restic_password") {
         docker run --rm authelia/authelia:4.39 authelia crypto rand --length 64 --charset alphanumeric |
           ForEach-Object { $_ -replace '^Random Value: ','' } | Set-Content -NoNewline "secrets/$n"
       }

2. Wachtwoord voor de database: kopieer `.env.example` naar `.env` en vul een willekeurig wachtwoord in.

3. Gebruikersbestand: kopieer `authelia/users.example.yml` naar `authelia/users.yml` en zet er de hash van je wachtwoord in:

       docker run --rm authelia/authelia:4.39 authelia crypto hash generate argon2 --password 'JOUW_WACHTWOORD'

## Opstarten

1. Docker Desktop starten
2. Containers starten:

       docker compose up -d

3. Publiek maken (PowerShell als administrator):

       tailscale funnel --bg http://127.0.0.1:80
       tailscale funnel status

## Publiek uitzetten

    tailscale funnel reset

## Diensten

Alle diensten zitten achter de login van Authelia, behalve de infopagina op `/`.

| Pad | Dienst |
|---|---|
| / | Infopagina: uitleg over de setup, met schema (zonder login) |
| /auth | Authelia, loginpagina (single sign-on) |
| /links/ | Linkding, bladwijzers bewaren met tags (Postgres-database op intern netwerk) |
| /pdf | Stirling-PDF, PDF's samenvoegen, splitsen en omzetten |
| /logs | Dozzle, logs van alle containers bekijken (alleen lezen) |
| /grafana | Grafana, grafieken van CPU, geheugen en verkeer per dienst (gegevens uit Prometheus) |
| /deadlines | Deadline-planner, eigen app (Python/Flask, code in `deadlines/`) |

## CI/CD

Workflow `.github/workflows/deadlines.yml` (GitHub Actions) voor de eigen app:

1. **test:** bij elke push en pull request die `deadlines/` wijzigt, voert GitHub de tests uit (`pytest`).
2. **image:** enkel op `main` en enkel als de tests geslaagd zijn: de Docker-image wordt gebouwd en gepubliceerd op `ghcr.io/hamekadam/deadlines` met de tags `main` en de korte commit-hash.
3. **uitrollen:** de container `deployer` op de laptop kijkt elke 5 minuten of er een nieuwe image met tag `main` is, en herstart de app dan met de nieuwe versie.

De laptop haalt de nieuwe versie zelf op. GitHub heeft dus geen toegang tot de laptop nodig.

Terug naar een oude versie: zet in `compose.yaml` bij `deadlines` de tag op de commit-hash van die versie, bv. `ghcr.io/hamekadam/deadlines:abc1234`, en doe `docker compose up -d deadlines`.

## Backups

Container `backup` (eigen image, zie `backup/`) maakt elke dag om 21u een backup met **restic**:

- **Wat:** een dump van de Linkding-database (`pg_dump`), een veilige kopie van de SQLite-databases (Authelia, deadlines, Grafana), de volumes van de diensten, en de geheimen die niet in Git staan (`secrets/`, `.env`, `authelia/users.yml`). Prometheus-metingen niet: die zijn niet belangrijk genoeg.
- **Waar:** naar twee plaatsen: lokaal (`backups/`) en buiten de laptop (Backblaze B2). Alles is versleuteld met het wachtwoord in `secrets/restic_password`.
- **Hoe lang:** 7 dagelijkse, 4 wekelijkse en 6 maandelijkse backups.

Het wachtwoord in `secrets/restic_password` moet ook **buiten de laptop** bewaard worden (wachtwoordmanager). Zonder dat wachtwoord zijn de backups onleesbaar.

Handige commando's:

    docker compose exec backup /scripts/backup.sh                 # nu een backup maken
    docker compose exec backup restic -r /repo-local snapshots    # lijst van backups
    docker compose exec backup /scripts/restore-test.sh b2        # laatste backup uit B2 terugzetten in restore-test/

Linkding-database terugzetten:

    docker compose stop linkding
    docker compose exec backup /scripts/restore-linkding.sh b2
    docker compose start linkding

**Restore getest op 11/12/2026:** bladwijzer verwijderd in Linkding, database teruggezet uit Backblaze B2 met `restore-linkding.sh b2`, bladwijzer was terug.

Traefik-dashboard: `http://localhost:8080/dashboard/` (alleen lokaal bereikbaar).
