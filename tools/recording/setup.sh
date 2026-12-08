#!/usr/bin/env bash
# One-shot set-up of everything the GIF recorder needs. Safe to re-run (every step is idempotent).
#
#   tools/recording/setup.sh                 # uses ~/dev/escriptorium and the v26.10 image
#   ESCRIPTORIUM_DIR=/path/to/escriptorium ESCRIPTORIUM_TAG=v26.10 tools/recording/setup.sh
#
# What it does: checks the tools, creates a Python venv (tools/recording/.venv) with Playwright + Chromium,
# starts a throwaway eScriptorium stack (docker project "escdocs", http://localhost:8080) with Elasticsearch,
# creates the demo accounts, seeds the demo project/images and the Junicode font, and downloads the two models.
# It never touches other docker projects or your own eScriptorium data.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
ESC_DIR="${ESCRIPTORIUM_DIR:-$HOME/dev/escriptorium}"
TAG="${ESCRIPTORIUM_TAG:-v26.10}"
PROJECT="${COMPOSE_PROJECT:-escdocs}"
BASE_URL="${BASE_URL:-http://localhost:8080}"
MODELS_DIR="${ESCRIPTORIUM_MODELS_DIR:-$HOME/escriptorium-demo-models}"
FONT_DIR="${ESCRIPTORIUM_FONTS_DIR:-$HOME/escriptorium-demo-fonts}"
JUNICODE_URL="${JUNICODE_URL:-https://github.com/psb1558/Junicode-font/releases/download/v2.226/Junicode_2.226.zip}"
VENV="$HERE/.venv"
IMAGE="registry.gitlab.com/scripta/escriptorium"

say() { printf '\n\033[1m== %s\033[0m\n' "$*"; }
need() { command -v "$1" >/dev/null 2>&1 || { echo "Missing prerequisite: $1 ($2)" >&2; exit 1; }; }
dc() { docker compose -p "$PROJECT" -f "$ESC_DIR/docker-compose.yml" -f "$HERE/demo-stack.override.yml" "$@"; }

say "1/7 Prerequisites"
need docker "https://docs.docker.com/engine/install/"
need ffmpeg "e.g. sudo apt install ffmpeg"
need python3 "Python 3.10+"
need curl "e.g. sudo apt install curl"
docker compose version >/dev/null || { echo "The docker compose plugin is required" >&2; exit 1; }
[ -f "$ESC_DIR/docker-compose.yml" ] || {
  echo "No eScriptorium checkout at $ESC_DIR. Clone it first:" >&2
  echo "  git clone https://gitlab.com/scripta/escriptorium.git $ESC_DIR   (or set ESCRIPTORIUM_DIR)" >&2
  exit 1; }
[ -f "$ESC_DIR/variables.env" ] || { echo "Missing $ESC_DIR/variables.env (copy it from variables.env.example if present)" >&2; exit 1; }
# Elasticsearch needs this on Linux
if [ "$(uname)" = Linux ] && [ "$(sysctl -n vm.max_map_count 2>/dev/null || echo 262144)" -lt 262144 ]; then
  echo "Elasticsearch needs vm.max_map_count>=262144: run  sudo sysctl -w vm.max_map_count=262144" >&2
fi

say "2/7 Python environment ($VENV)"
[ -d "$VENV" ] || python3 -m venv "$VENV"
"$VENV/bin/pip" install -q --upgrade pip
"$VENV/bin/pip" install -q -r "$HERE/requirements.txt"
"$VENV/bin/python" -m playwright install chromium
echo "If Chromium fails to start later, run once: $VENV/bin/python -m playwright install-deps chromium"

say "3/7 eScriptorium $TAG image"
docker pull "$IMAGE:$TAG"
docker tag "$IMAGE:$TAG" "$IMAGE:latest"      # docker-compose.yml uses :latest

say "4/7 Starting the demo stack (project $PROJECT)"
dc up -d
echo -n "Waiting for $BASE_URL "
for _ in $(seq 1 90); do
  code=$(curl -s -o /dev/null -w '%{http_code}' "$BASE_URL/" || true)
  [ "$code" = 200 ] || [ "$code" = 302 ] && break
  echo -n .; sleep 5
done
echo " HTTP $code"
[ "$code" = 200 ] || [ "$code" = 302 ] || { echo "The stack did not come up; see: docker compose -p $PROJECT logs web" >&2; exit 1; }

say "5/7 Demo accounts, project and font"
dc exec -T web python manage.py shell < "$HERE/seed_user.py"
mkdir -p "$FONT_DIR"
if [ ! -f "$FONT_DIR/Junicode-Regular.ttf" ]; then
  tmp="$(mktemp -d)"
  if curl -fsSL "$JUNICODE_URL" -o "$tmp/j.zip" && (cd "$tmp" && python3 -m zipfile -e j.zip x); then
    f="$(find "$tmp/x" -name 'Junicode-Regular.ttf' | head -1)"
    [ -n "$f" ] && cp "$f" "$FONT_DIR/Junicode-Regular.ttf"
  fi
  rm -rf "$tmp"
fi
if [ -f "$FONT_DIR/Junicode-Regular.ttf" ]; then
  docker cp "$FONT_DIR/Junicode-Regular.ttf" "${PROJECT}-web-1:/tmp/Junicode-Regular.ttf"
  dc exec -T web python manage.py shell < "$HERE/seed_font.py"
else
  echo "WARNING: Junicode not downloaded; put Junicode-Regular.ttf in $FONT_DIR and re-run (needed by transcribe/choose_font.gif)." >&2
fi
(cd "$ROOT" && "$VENV/bin/python" -m tools.recording.seed --base-url "$BASE_URL")

say "6/7 Models (downloaded with htrmopo from Zenodo)"
mkdir -p "$MODELS_DIR"
# file name expected by the scenarios | DOI | file produced by `htrmopo get`
fetch_model() {
  local name="$1" doi="$2" src="$3"
  [ -f "$MODELS_DIR/$name" ] && { echo "have $name"; return; }
  echo "Fetching $name ($doi)"
  dc exec -T web sh -c "rm -rf /tmp/htrmopo_dl && mkdir /tmp/htrmopo_dl && htrmopo get -o /tmp/htrmopo_dl $doi >/dev/null"
  docker cp "${PROJECT}-web-1:/tmp/htrmopo_dl/$src" "$MODELS_DIR/$name"
  dc exec -T web rm -rf /tmp/htrmopo_dl
}
fetch_model ppocrv6_medium.safetensors   "${PPOCR_DOI:-10.5281/zenodo.21788410}" medium.safetensors      # PP-OCRv6 medium (recognition)
fetch_model dfine_ladas_medium.safetensors "${DFINE_DOI:-10.5281/zenodo.18715373}" ladas_m.safetensors   # D-FINE LADaS medium (regions)

say "7/7 Search index and sanity check"
dc exec -T web python manage.py index --drop >/dev/null 2>&1 || echo "(search index not built yet; the search scenarios rebuild it themselves)"
"$VENV/bin/python" -m tools.recording --list >/dev/null && echo "Recorder OK."

cat <<EOM

Done. Record with:
  source $VENV/bin/activate
  python -m tools.recording --list
  python -m tools.recording --gif predict/predict_segmentation.gif
  python -m tools.recording                      # everything (about 30 min)
Stop the stack with:  docker compose -p $PROJECT -f $ESC_DIR/docker-compose.yml -f $HERE/demo-stack.override.yml stop
EOM
