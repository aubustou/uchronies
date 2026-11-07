#!/usr/bin/env bash
# Enveloppe du hook pre-commit qui valide le corpus.
#
# pre-commit ne sait pas installer ce dépôt lui-même : pour un hook `local`, le
# `.` d'`additional_dependencies` désigne le paquet fictif de son cache, pas le
# projet. La commande vient donc de l'installation de développement que le
# README demande avant `pre-commit install`. Sans elle, le hook échouait sur un
# « Executable `uchronies-verifier` not found » qui ne disait pas quoi faire —
# dans un worktree neuf ou chez un agent, c'est l'échec le plus probable.
set -euo pipefail

if ! command -v uchronies-verifier > /dev/null 2>&1; then
    echo "uchronies-verifier est introuvable dans le PATH." 1>&2
    echo "Installe le dépôt avant de commiter : python -m pip install -e \".[dev]\"" 1>&2
    exit 1
fi

exec uchronies-verifier "$@"
