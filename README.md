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

1. Drie willekeurige geheimen voor Authelia, elk in een eigen bestand in `secrets/`:

       mkdir secrets
       foreach ($n in "authelia_jwt_secret","authelia_session_secret","authelia_storage_key") {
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

Alle diensten zitten achter de login van Authelia.

| Pad | Dienst |
|---|---|
| /auth | Authelia, loginpagina (single sign-on) |
| /links/ | Linkding, bladwijzers bewaren met tags (Postgres-database op intern netwerk) |
| /pdf | Stirling-PDF, PDF's samenvoegen, splitsen en omzetten |
| /logs | Dozzle, logs van alle containers bekijken (alleen lezen) |
| /grafana | Grafana, grafieken van CPU, geheugen en verkeer per dienst (gegevens uit Prometheus) |
| /deadlines | Deadline-planner, eigen app (Python/Flask, code in `deadlines/`) |
| /whoami | testdienst |

Traefik-dashboard: `http://localhost:8080/dashboard/` (alleen lokaal bereikbaar).
