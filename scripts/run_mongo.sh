#!/usr/bin/env bash
set -euo pipefail

NAME="catalogue-mongo"
IMAGE="mongo:8.0"
PORT="27017"
VOLUME="catalogue-mongo-data"

if docker ps -a --format '{{.Names}}' | grep -qx "$NAME"; then
  echo "Starting existing container: $NAME"
  docker start "$NAME" >/dev/null
else
  echo "Creating container: $NAME"
  docker run -d \
    --name "$NAME" \
    -p "$PORT:27017" \
    -v "$VOLUME:/data/db" \
    "$IMAGE" >/dev/null
fi

echo "Waiting for MongoDB to accept connections..."
for _ in $(seq 1 30); do
  if docker exec "$NAME" mongosh --quiet --eval 'db.runCommand({ ping: 1 }).ok' 2>/dev/null | grep -q 1; then
    echo "MongoDB is ready on mongodb://localhost:$PORT"
    exit 0
  fi
  sleep 1
done

echo "MongoDB did not become ready in time" >&2
exit 1
