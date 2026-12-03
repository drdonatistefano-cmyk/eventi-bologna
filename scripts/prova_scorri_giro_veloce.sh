#!/bin/bash
# 3/12/2026 (Stefano: «perché impieghi sempre così tanto tempo?»): lo stesso giro completo di prova_scorri_giro.py, ma
# telefono e PC e due gruppi di città insieme (4 giri in parallelo): da circa 25 a circa 7 minuti, stessi controlli.
cd "$(dirname "$0")/.." || exit 1
A="Milano,Ferrara,Modena"; B="Bologna,Firenze,Ravenna,Forlì-Cesena"; i=0; pids=()
for solo in telefono PC; do for c in "$A" "$B"; do i=$((i+1))
  python3 scripts/prova_scorri_giro.py --solo $solo --citta "$c" --porta $((8810+i)) > /tmp/giro_$i.out 2>&1 & pids+=($!)
done; done
esito=0; for p in "${pids[@]}"; do wait $p || esito=1; done
grep -h "DIFETTO" /tmp/giro_[1-4].out; grep -h "^prova_scorri_giro" /tmp/giro_[1-4].out
[ $esito = 0 ] && echo "giro veloce: riuscito" || echo "giro veloce: DIFETTI"
exit $esito
