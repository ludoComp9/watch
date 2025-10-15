#!/bin/bash
set -e

echo "[INFO] Starting monitor loop..."
while true; do
    python3 watch.py "$@"
    echo "[INFO] Sleeping 1 hour..."
    sleep 3600
done