#!/usr/bin/env bash
# Enveloppe du hook pre-commit qui valide le corpus.
#
# pre-commit ne sait pas installer ce dépôt lui-même : pour un hook `local`, le
# `.` d'`additional_dependencies` désigne le paquet fictif de son cache, pas le
# projet. L'enveloppe prépare donc l'installation de développement dans le
# .venv du dépôt, y compris dans un clone ou un worktree neuf.
set -euo pipefail

racine_depot="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
venv="${racine_depot}/.venv"

if [[ ! -d "$venv" ]]; then
    python3 -m venv "$venv"
fi

source "$venv/bin/activate"

if [[ ! -x "$venv/bin/uchronies-verifier" ]]; then
    python -m pip install -e "${racine_depot}[dev]"
fi

exec uchronies-verifier "$@"
