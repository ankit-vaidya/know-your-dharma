#!/bin/bash
# Creates Keycloak's database and owner the first time PostgreSQL starts with an
# empty data volume (the postgres image runs /docker-entrypoint-initdb.d once).
# Values come from .env via docker-compose.yml. Nothing runs on an existing volume.
set -euo pipefail

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
  -v kuser="$KEYCLOAK_DB_USER" -v kpw="$KEYCLOAK_DB_PASSWORD" -v kdb="$KEYCLOAK_DB_NAME" <<'SQL'
CREATE USER :"kuser" WITH PASSWORD :'kpw';
CREATE DATABASE :"kdb" OWNER :"kuser";
SQL
