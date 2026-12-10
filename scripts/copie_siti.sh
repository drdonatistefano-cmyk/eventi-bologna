#!/bin/bash
# Copie dei quattro siti per le prove nel browser della Verifica (9/12/2026): senza foto e senza le pagine di ogni scheda.
set -e
DEST=$1; OWNER=$2; mkdir -p "$DEST"
copia() { r=$1; shift
  rm -rf "$DEST/$r"
  git clone -q --depth 1 --filter=blob:none --no-checkout "https://github.com/$OWNER/$r.git" "$DEST/$r"
  git -C "$DEST/$r" sparse-checkout set --no-cone '/*' "$@"
  git -C "$DEST/$r" checkout -q
  echo "$r: $(find "$DEST/$r" -type f -not -path '*/.git/*' | wc -l) file, $(du -sh --exclude=.git "$DEST/$r" | cut -f1)"
}
copia achplaces '!/f/' '!/luogo/' '!/comune/' '!/en/luogo/' '!/en/comune/' '!/wiki/'
copia achdinners.com '!/locale/'
copia eventi-bologna '!/evento/' '!/*/evento/'
copia achdishes   # Dishes si pubblica dal ramo così com'è (nessun pubblica.yml)
# Places e Dinners non pubblicano il repository così com'è: lo ricostruiscono (pubblica.yml). Stessi passi, nella cartella _site.
sito() { r=$1; shift; d="$DEST/$r"; rm -rf "$d/_site"; mkdir "$d/_site"
  for f in "$d"/* "$d"/.nojekyll; do b=$(basename "$f"); case "$b" in sorgenti|README.md|_site) ;; *) [ -e "$f" ] && cp -r "$f" "$d/_site/" ;; esac; done
  (cd "$d" && "$@")
  echo "$r: copia come pubblicata in $d/_site"
}
(cd "$DEST/achplaces" && python3 sorgenti/scorri/costruisci.py)
sito achplaces python3 sorgenti/scorri/radice.py _site
sito achdinners.com python3 scripts/radice.py _site
# 10/12/2026: come nella pubblicazione, la prima schermata scritta nella pagina (istantanea), così la misura è quella del sito
python3 "$(dirname "$0")/istantanea.py" "$DEST/achplaces/_site" --parti vista,sezioni,filtri --memoria ach-places-scorri-2 --nascondi carica || true
python3 "$(dirname "$0")/istantanea.py" "$DEST/achdinners.com/_site" --parti vista,sezioni,tempo,dove,filtri --memoria ach-scorri-dinners --nascondi carica || true
