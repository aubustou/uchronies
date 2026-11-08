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
    if command -v python3 > /dev/null 2>&1; then
        python3 -m venv "$venv"
    elif command -v python > /dev/null 2>&1; then
        python -m venv "$venv"
    else
        echo "Python 3 est introuvable : installe-le pour créer le .venv local." 1>&2
        exit 1
    fi
fi

if [[ -f "$venv/bin/activate" ]]; then
    dossier_bin="$venv/bin"
    python_venv="$dossier_bin/python"
    verificateur="$dossier_bin/uchronies-verifier"
elif [[ -f "$venv/Scripts/activate" ]]; then
    dossier_bin="$venv/Scripts"
    python_venv="$dossier_bin/python.exe"
    verificateur="$dossier_bin/uchronies-verifier.exe"
else
    echo "Le .venv local est incomplet : ni bin/activate ni Scripts/activate dans $venv." 1>&2
    echo "Recrée cet environnement avec Python 3 avant de relancer la vérification." 1>&2
    exit 1
fi

if [[ ! -x "$python_venv" ]]; then
    echo "Le .venv local est incomplet : son interpréteur Python est introuvable ($python_venv)." 1>&2
    echo "Recrée cet environnement avec Python 3 avant de relancer la vérification." 1>&2
    exit 1
fi

source "$dossier_bin/activate"

if [[ ! -x "$verificateur" ]]; then
    "$python_venv" -m pip install -e "${racine_depot}[dev]"
fi

exec "$verificateur" "$@"
