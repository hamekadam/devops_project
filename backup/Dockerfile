# Kleine image met alles wat nodig is voor de backups
FROM alpine:3.22

# restic: versleutelde backups
# postgresql17-client: pg_dump en psql voor de Linkding-database (zelfde hoofdversie als de server)
# sqlite: veilige kopie van SQLite-databases terwijl de app draait
# tzdata: zodat de planning in Belgische tijd loopt
RUN apk add --no-cache restic postgresql17-client sqlite tzdata

COPY entrypoint.sh backup.sh restore-test.sh restore-linkding.sh /scripts/
RUN chmod +x /scripts/*.sh

ENTRYPOINT ["/scripts/entrypoint.sh"]
