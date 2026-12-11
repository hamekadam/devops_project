# Self-hosted setup

Projectopdracht DevOps, AP Hogeschool. Self-hosted omgeving met Docker Compose, draait op mijn eigen laptop (Windows, Docker Desktop).

## Hoe het verkeer loopt

```
internet → Tailscale Funnel (HTTPS) → laptop → Traefik (127.0.0.1:80) → dienst
```

- **Tailscale Funnel** maakt de laptop publiek bereikbaar op `https://hamekadam.tailc2c108.ts.net`, zonder poorten open te zetten op de router. Tailscale regelt het HTTPS-certificaat.
- **Traefik** luistert alleen op `127.0.0.1`, dus niemand op het lokale netwerk kan er rechtstreeks aan. Traefik verdeelt het verkeer over de diensten op basis van het pad.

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

| Pad | Dienst |
|---|---|
| /whoami | testdienst |

Traefik-dashboard: `http://localhost:8080/dashboard/` (alleen lokaal bereikbaar).
