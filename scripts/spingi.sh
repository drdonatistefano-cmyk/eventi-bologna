#!/usr/bin/env bash
# 28/12/2026: manda sul ramo i salvataggi già fatti (commit), senza litigare con gli altri giri.
# uso: bash scripts/spingi.sh   (dopo git add e git commit; esce con errore se non è riuscito)
# Prima ogni flusso lo faceva a modo suo: «Sentinella» (3 ore di lavoro) provava una volta sola, «Coordinate dei luoghi» dopo un
# conflitto restava col rebase a metà e i tentativi dopo fallivano tutti (27/12: giro perso).
set -u
RAMO="${GITHUB_REF_NAME:-main}"
for i in 1 2 3 4 5 6 7 8; do
  git rebase --abort 2>/dev/null
  git fetch -q origin "$RAMO"
  if git rebase -q --autostash -X theirs "origin/$RAMO"; then
    # le modifiche non salvate messe da parte possono tornare in conflitto: vale ciò che è già sul ramo
    if [ -n "$(git ls-files -u)" ]; then
      git ls-files -u | cut -f2 | sort -u | xargs -d '\n' git checkout -q --ours -- ; git reset -q; git stash drop -q 2>/dev/null
    fi
    if git push -q origin "HEAD:$RAMO"; then echo "salvato al tentativo $i"; exit 0; fi
  fi
  sleep $((${PAUSA:-4} * i))
done
git rebase --abort 2>/dev/null
echo "non salvato dopo 8 tentativi"; exit 1
