#!/usr/bin/env bash
# Idempotent dependency setup for the bot project.
# Runs after the repository is checked out. Safe to run repeatedly.
set -euo pipefail

# Resolve the repository root regardless of where the script is invoked from.
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

# The default image ships Python 3.12 but not the venv module. Install it once
# (no-op when already present).
if ! dpkg -s python3.12-venv >/dev/null 2>&1; then
  echo "Installing python3.12-venv..."
  sudo apt-get update -qq
  sudo apt-get install -y -qq python3.12-venv
fi

# Create the virtual environment if it does not already exist.
if [ ! -x ".venv/bin/python" ]; then
  echo "Creating virtual environment at .venv..."
  python3 -m venv .venv
fi

echo "Installing Python dependencies..."
.venv/bin/python -m pip install --upgrade pip
.venv/bin/pip install -r requirements-dev.txt

echo "Install complete."
