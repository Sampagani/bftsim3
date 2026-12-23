#!/usr/bin/env bash
# Banc de vérification visuelle (tâche A09) : ferme d'exemple + serveur BFTSim + app web + captures.
# Usage : npm run captures [-- <nom>]   → docs/captures/<nom>/ (par défaut « courant »).
set -euo pipefail
if curl -s localhost:8000 >/dev/null || curl -s localhost:8081 >/dev/null; then echo "ports 8000 ou 8081 déjà pris" >&2; exit 1; fi
ICI="$(cd "$(dirname "$0")/.." && pwd)"
RACINE="$(cd "$ICI/.." && pwd)"
NOM="${1:-courant}"
TMP="$(mktemp -d)"
SORTIE="$ICI/docs/captures/$NOM"
mkdir -p "$SORTIE"
nettoyer() {
  for p in ${PID_API:-} ${PID_WEB:-}; do kill -- "-$p" 2>/dev/null || true; done
  rm -rf "$TMP"
}
trap nettoyer EXIT

echo "1/4 ferme d'exemple"
PYTHONPATH="$RACINE" python3 "$ICI/outils/ferme_exemple.py" "$TMP" 2>/dev/null

echo "2/4 serveur BFTSim (port 8000)"
setsid bash -c "cd '$RACINE' && BFTSIM_DB='$TMP/demo.db' BFTSIM_SCENARIOS='$TMP/scenarios' BFTSIM_TRAVAILLEUR_API=1 BFTSIM_RECHERCHE_ESSAI=1 BFTSIM_LIMITE_MINUTE=0 \
  BFTSIM_CORS=http://localhost:8081 exec python3 -m uvicorn bftsim3.api:app --port 8000" >"$TMP/api.log" 2>&1 &
PID_API=$!

echo "3/4 app web (port 8081)"
# CAPTURES_SUPABASE=1 : faux Supabase (adresse locale imitée par captures.js) pour les écrans de
# recherche et de partage. Aucune vraie clé : « cle-factice-banc » n'ouvre rien.
ENV_WEB=""
if [ "${CAPTURES_SUPABASE:-}" = 1 ]; then
  ENV_WEB="EXPO_PUBLIC_SUPABASE_URL=http://localhost:54399 EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY=cle-factice-banc"
fi
setsid bash -c "cd '$ICI' && $ENV_WEB EXPO_OFFLINE=1 CI=1 exec npx expo start --web --port 8081 ${CAPTURES_SUPABASE:+--clear}" >"$TMP/web.log" 2>&1 &
PID_WEB=$!
for _ in $(seq 1 120); do curl -sf http://localhost:8000/api/sante >/dev/null && curl -sf http://localhost:8081 >/dev/null && break; sleep 2; done

echo "    attente du calcul des plans"
CODE="$(cat "$TMP/code.txt")"
for _ in $(seq 1 150); do
  curl -s -H "Authorization: Bearer $CODE" http://localhost:8000/api/bassins | grep -q '"calcul"' || break; sleep 2
done
echo "4/4 captures → $SORTIE"
node "$ICI/outils/captures.js" "$SORTIE" "$CODE"
# Images allégées (palette 256 couleurs) pour garder le dépôt léger.
python3 -c "
import glob, sys
from PIL import Image
for f in glob.glob(sys.argv[1] + '/*.png'):
    Image.open(f).convert('RGB').quantize(256).save(f, optimize=True)
" "$SORTIE"
