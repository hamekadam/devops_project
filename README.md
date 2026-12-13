# Self-hosted setup - DevOps

Projectopdracht DevOps van Adam Akarom (2ITAI).

- URL: https://hamekadam.tailc2c108.ts.net
- Documentatie (diensten en deployment): op de startpagina van de URL, bron in `info/index.html`
- Gebruikersnaam en wachtwoord om te kijken: staan in de inzending op DigitAP (niet in Git)

Alles draait met Docker Compose op mijn laptop (Windows met Docker Desktop) en is publiek bereikbaar via Tailscale Funnel.

## Wat je nodig hebt

- Docker Desktop (op Windows met WSL2)
- Git
- een Tailscale-account
- een Backblaze B2-bucket met een sleutel (voor de backups)

## Manuele stappen

### 1. Omgevingsvariabelen

Kopieer `.env.example` naar `.env` en vul in:

- `LINKDING_DB_PASSWORD`: zelf gekozen wachtwoord voor de database van Linkding
- `B2_BUCKET`, `B2_S3_ENDPOINT`: naam en endpoint van de bucket in Backblaze
- `B2_ACCOUNT_ID`, `B2_ACCOUNT_KEY`: keyID en applicationKey van een sleutel met lees- en schrijfrechten op enkel die bucket

### 2. Secrets

Deze bestanden staan niet in Git en moet je zelf maken in de map `secrets/`. Elk bestand bevat een lange willekeurige tekst zonder enter op het einde.

| Bestand | Gebruikt door | Waarvoor |
|---|---|---|
| `secrets/authelia_jwt_secret` | Authelia | ondertekenen van links |
| `secrets/authelia_session_secret` | Authelia | ondertekenen van de login-cookie |
| `secrets/authelia_storage_key` | Authelia | versleutelen van de database van Authelia |
| `secrets/restic_password` | backup | versleutelen van de backups (ook buiten de laptop bewaren!) |

In PowerShell:

    mkdir secrets
    foreach ($n in "authelia_jwt_secret","authelia_session_secret","authelia_storage_key","restic_password") {
      docker run --rm authelia/authelia:4.39 authelia crypto rand --length 64 --charset alphanumeric |
        ForEach-Object { $_ -replace '^Random Value: ','' } | Set-Content -NoNewline "secrets/$n"
    }

### 3. Gebruikers van Authelia

Kopieer `authelia/users.example.yml` naar `authelia/users.yml`. Maak voor elke gebruiker een hash van het wachtwoord en zet die bij `password`:

    docker run --rm authelia/authelia:4.39 authelia crypto hash generate argon2 --password 'WACHTWOORD'

### 4. Eigen adres

Gebruik je een ander Tailscale-adres, verander dan `hamekadam.tailc2c108.ts.net` in `authelia/configuration.yml` en in `compose.yaml` (bij Linkding, Dozzle en Grafana). Verander in `compose.yaml` ook `ghcr.io/hamekadam/deadlines` naar je eigen GitHub-naam.

### 5. Opstarten

    docker compose up -d --build

### 6. Tailscale Funnel

1. Tailscale installeren en inloggen.
2. In de beheerconsole (DNS) MagicDNS en HTTPS Certificates aanzetten.
3. In PowerShell als administrator:

       tailscale funnel --bg http://127.0.0.1:80

   De eerste keer geeft Tailscale een link om Funnel toe te laten in de policy.

### 7. Backups testen

    docker compose exec backup /scripts/backup.sh

Daarna gebeurt het elke dag om 21u (de laptop moet dan aanstaan).

Linkding-database terugzetten uit Backblaze:

    docker compose stop linkding
    docker compose exec backup /scripts/restore-linkding.sh b2
    docker compose start linkding

### 8. CI/CD

De workflow `.github/workflows/deadlines.yml` zet de image van de eigen app op ghcr.io. Na de eerste run moet het package `deadlines` publiek staan (op GitHub: Packages, deadlines, Package settings), zodat de container `deployer` de nieuwe versies kan ophalen.
