#!/usr/bin/env bash
# Audit en LECTURE SEULE d'un DGX Spark avant toute installation.
#
# Ne modifie rien : aucune installation, aucun téléchargement, aucun service
# démarré ou arrêté. Chaque commande absente est notée comme telle.
# Usage : bash scripts/audit_spark.sh [URL_API]   (défaut : http://127.0.0.1:8000/v1)
# Sortie : audit-spark-<date>.txt dans le dossier courant.

set -u
URL="${1:-http://127.0.0.1:8000/v1}"
SORTIE="audit-spark-$(date -u +%Y%m%dT%H%M%SZ).txt"

section() { printf '\n===== %s =====\n' "$1"; }
essaie() {  # essaie <description> <commande...>
  printf '\n$ %s\n' "${*:2}"
  if command -v "$2" >/dev/null 2>&1; then "${@:2}" 2>&1 | head -n 80; else echo "(absent : $2)"; fi
}

{
  section "Système"
  essaie "date" date -u
  essaie "noyau" uname -a
  essaie "distribution" cat /etc/os-release
  essaie "DGX OS" cat /etc/dgx-release
  essaie "processeurs" lscpu
  essaie "mémoire" free -h
  essaie "disques" df -h / /home /var/lib/docker
  essaie "durée de fonctionnement" uptime

  section "GPU, pilote et CUDA"
  essaie "nvidia-smi" nvidia-smi
  essaie "nvidia-smi requête" nvidia-smi --query-gpu=name,driver_version,memory.total,memory.used,power.draw,power.limit,temperature.gpu --format=csv
  essaie "nvcc" nvcc --version
  ls -d /usr/local/cuda* 2>/dev/null || echo "(aucun /usr/local/cuda*)"
  essaie "bibliothèques CUDA" sh -c "ldconfig -p | grep -E 'libcudart|libcublas|libnccl|libcudnn' | head -20"

  section "Python et moteurs d'inférence"
  essaie "python" python3 --version
  essaie "paquets" sh -c "python3 -m pip list 2>/dev/null | grep -iE '^(vllm|torch|transformers|flashinfer|sglang|tensorrt|openai|jsonschema|pypdf) ' "
  essaie "vllm" vllm --version
  essaie "sglang" python3 -c "import sglang; print(sglang.__version__)"
  essaie "trtllm" trtllm-serve --help

  section "Conteneurs"
  essaie "docker" docker version --format '{{.Server.Version}}'
  essaie "images" sh -c "docker images --format '{{.Repository}}:{{.Tag}} {{.Size}}' | grep -iE 'vllm|sglang|tensorrt|nim|nemotron|triton' "
  essaie "conteneurs actifs" docker ps --format '{{.Names}} {{.Image}} {{.Status}} {{.Ports}}'
  essaie "runtime nvidia" sh -c "docker info 2>/dev/null | grep -i runtime"

  section "Modèles présents (cache Hugging Face et dossiers usuels)"
  for d in "${HF_HOME:-$HOME/.cache/huggingface}/hub" /models /data/models "$HOME/models"; do
    [ -d "$d" ] && { echo "--- $d"; du -sh "$d"/* 2>/dev/null | sort -h | tail -30; }
  done
  essaie "fichiers Nemotron" sh -c "find / -xdev -maxdepth 6 -iname '*nemotron*' -type d 2>/dev/null | head -20"

  section "Services et ports à l'écoute"
  essaie "ports" sh -c "ss -ltnp 2>/dev/null | grep -E ':(8000|8080|30000|11434|3000)\\b' || ss -ltn"
  essaie "processus d'inférence" sh -c "ps -eo pid,etime,rss,args | grep -iE 'vllm|sglang|trtllm|llama' | grep -v grep"

  section "API locale ($URL)"
  essaie "modèles servis" curl -sS --max-time 10 "$URL/models"
  essaie "complétion courte" curl -sS --max-time 120 "$URL/chat/completions" -H 'Content-Type: application/json' \
    -d '{"model":"nemotron-3.5-super-vl","messages":[{"role":"user","content":"Réponds seulement : prêt."}],"max_tokens":16,"chat_template_kwargs":{"enable_thinking":false}}'

  section "Exposition réseau (l'API ne doit pas être joignable depuis Internet)"
  essaie "adresses" ip -brief addr
  essaie "pare-feu" sh -c "sudo -n ufw status 2>/dev/null || echo '(ufw : droits insuffisants ou absent)'"
} > "$SORTIE" 2>&1

echo "Audit écrit dans $SORTIE — relisez-le avant de le partager (noms d'hôtes, adresses)."
