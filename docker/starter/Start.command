#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/../.."
if ! command -v docker >/dev/null || ! docker info >/dev/null 2>&1; then
  echo 'Bitte Docker Desktop installieren/starten und erneut versuchen.'
  exit 1
fi
docker compose -f docker/starter/compose.yaml up --build -d --wait
printf '%s\n' 'Siveron: http://127.0.0.1:5555'
