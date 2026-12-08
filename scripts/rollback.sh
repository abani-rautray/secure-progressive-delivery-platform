#!/bin/bash

set -e

APP_NAME=${1:-backend-rollout}
NAMESPACE=${2:-production}

echo "=========================================="
echo "Rollback Application"
echo "=========================================="

echo "[INFO] Rolling back: $APP_NAME"

kubectl argo rollouts undo $APP_NAME -n "$NAMESPACE"

echo "[INFO] Rollback Triggered"