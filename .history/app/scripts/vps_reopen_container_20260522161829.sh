#!/usr/bin/env bash
set -euo pipefail

# Simple helper to rebuild and reopen the dev container on VPS.
# Run this inside the repo folder on the VPS.

echo "[1/2] Rebuild dev container"
/devcontainer-cli up --workspace-folder . --remove-existing-container

echo "[2/2] Reopen in container (VS Code UI required)"
echo "In VS Code: Dev Containers: Reopen in Container"
