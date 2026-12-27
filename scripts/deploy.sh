#!/usr/bin/env sh
set -eu

# Local/container deployment helper. Cloud platforms should deploy the perez/main
# branch through their own Git integration and inject secrets through their UI.
docker compose build
docker compose up -d
docker compose ps
