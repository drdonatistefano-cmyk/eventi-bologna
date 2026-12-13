#!/usr/bin/env bash
# Salva i dati di un flusso su main senza litigare con gli altri flussi che girano nello stesso momento.
# uso: bash scripts/salva.sh "Messaggio del commit" file1 file2 ...
# - versioni.js (impronte di tutti i file dati) lo riscrive dopo aver preso le modifiche degli altri,
#   così un conflitto su versioni.js non blocca più il salvataggio (successo l'11/11/2026 col cinema);
# - esce con errore se dopo 5 tentativi il push non è riuscito (regola 8 bis.3: un flusso verde deve aver salvato).
set -u
MSG="$1"; shift
# 30/11/2026: un giro lanciato su un ramo di prova salva sul suo ramo, MAI su main. Prima salvava su main e portava con sé
# i commit del ramo: la scheda Club è andata online senza il «pubblica» (Stefano l'ha poi tenuta).
RAMO="${GITHUB_REF_NAME:-main}"
git config user.name "github-actions[bot]"
git config user.email "github-actions[bot]@users.noreply.github.com"
python3 scripts/versioni.py
# file delle impronte di tutte le città: solo quelli che esistono (git add si ferma su un file mancante)
fissi() { for f in versioni.js index.html eventi-presto.js eventi-resto.js milano/versioni.js milano/index.html milano/eventi-presto.js milano/eventi-resto.js ravenna/versioni.js ravenna/index.html ravenna/eventi-presto.js ravenna/eventi-resto.js ferrara/versioni.js ferrara/index.html ferrara/eventi-presto.js ferrara/eventi-resto.js modena/versioni.js modena/index.html modena/eventi-presto.js modena/eventi-resto.js forli-cesena/versioni.js forli-cesena/index.html forli-cesena/eventi-presto.js forli-cesena/eventi-resto.js firenze/versioni.js fermo/versioni.js ascoli-piceno/versioni.js macerata/versioni.js pesaro-urbino/versioni.js ancona/versioni.js prato/versioni.js pistoia/versioni.js belluno/versioni.js rovigo/versioni.js vicenza/versioni.js teramo/versioni.js pescara/versioni.js l-aquila/versioni.js chieti/versioni.js salerno/versioni.js caserta/versioni.js avellino/versioni.js rieti/versioni.js latina/versioni.js frosinone/versioni.js vercelli/versioni.js novara/versioni.js cuneo/versioni.js savona/versioni.js la-spezia/versioni.js verbania/versioni.js biella/versioni.js asti/versioni.js alessandria/versioni.js reggio-calabria/versioni.js benevento/versioni.js campobasso/versioni.js viterbo/versioni.js udine/versioni.js pordenone/versioni.js treviso/versioni.js bergamo/versioni.js brescia/versioni.js matera/versioni.js imperia/versioni.js como/versioni.js perugia/versioni.js brindisi/versioni.js sassari/versioni.js arezzo/versioni.js siena/versioni.js livorno/versioni.js pisa/versioni.js varese/versioni.js trieste/versioni.js trento/versioni.js bolzano/versioni.js cagliari/versioni.js padova/versioni.js mantova/versioni.js palermo/versioni.js lecce/versioni.js bari/versioni.js genova/versioni.js venezia/versioni.js napoli/versioni.js verona/versioni.js roma/versioni.js piacenza/versioni.js reggio-emilia/versioni.js parma/versioni.js torino/versioni.js rimini/versioni.js firenze/index.html fermo/index.html ascoli-piceno/index.html macerata/index.html pesaro-urbino/index.html ancona/index.html prato/index.html pistoia/index.html belluno/index.html rovigo/index.html vicenza/index.html teramo/index.html pescara/index.html l-aquila/index.html chieti/index.html salerno/index.html caserta/index.html avellino/index.html rieti/index.html latina/index.html frosinone/index.html vercelli/index.html novara/index.html cuneo/index.html savona/index.html la-spezia/index.html verbania/index.html biella/index.html asti/index.html alessandria/index.html reggio-calabria/index.html benevento/index.html campobasso/index.html viterbo/index.html udine/index.html pordenone/index.html treviso/index.html bergamo/index.html brescia/index.html matera/index.html imperia/index.html como/index.html perugia/index.html brindisi/index.html sassari/index.html arezzo/index.html siena/index.html livorno/index.html pisa/index.html varese/index.html trieste/index.html trento/index.html bolzano/index.html cagliari/index.html padova/index.html mantova/index.html palermo/index.html lecce/index.html bari/index.html genova/index.html venezia/index.html napoli/index.html verona/index.html roma/index.html piacenza/index.html reggio-emilia/index.html parma/index.html torino/index.html rimini/index.html firenze/eventi-presto.js fermo/eventi-presto.js ascoli-piceno/eventi-presto.js macerata/eventi-presto.js pesaro-urbino/eventi-presto.js ancona/eventi-presto.js prato/eventi-presto.js pistoia/eventi-presto.js belluno/eventi-presto.js rovigo/eventi-presto.js vicenza/eventi-presto.js teramo/eventi-presto.js pescara/eventi-presto.js l-aquila/eventi-presto.js chieti/eventi-presto.js salerno/eventi-presto.js caserta/eventi-presto.js avellino/eventi-presto.js rieti/eventi-presto.js latina/eventi-presto.js frosinone/eventi-presto.js vercelli/eventi-presto.js novara/eventi-presto.js cuneo/eventi-presto.js savona/eventi-presto.js la-spezia/eventi-presto.js verbania/eventi-presto.js biella/eventi-presto.js asti/eventi-presto.js alessandria/eventi-presto.js reggio-calabria/eventi-presto.js benevento/eventi-presto.js campobasso/eventi-presto.js viterbo/eventi-presto.js udine/eventi-presto.js pordenone/eventi-presto.js treviso/eventi-presto.js bergamo/eventi-presto.js brescia/eventi-presto.js matera/eventi-presto.js imperia/eventi-presto.js como/eventi-presto.js perugia/eventi-presto.js brindisi/eventi-presto.js sassari/eventi-presto.js arezzo/eventi-presto.js siena/eventi-presto.js livorno/eventi-presto.js pisa/eventi-presto.js varese/eventi-presto.js trieste/eventi-presto.js trento/eventi-presto.js bolzano/eventi-presto.js cagliari/eventi-presto.js padova/eventi-presto.js mantova/eventi-presto.js palermo/eventi-presto.js lecce/eventi-presto.js bari/eventi-presto.js genova/eventi-presto.js venezia/eventi-presto.js napoli/eventi-presto.js verona/eventi-presto.js roma/eventi-presto.js piacenza/eventi-presto.js reggio-emilia/eventi-presto.js parma/eventi-presto.js torino/eventi-presto.js rimini/eventi-presto.js firenze/eventi-resto.js fermo/eventi-resto.js ascoli-piceno/eventi-resto.js macerata/eventi-resto.js pesaro-urbino/eventi-resto.js ancona/eventi-resto.js prato/eventi-resto.js pistoia/eventi-resto.js belluno/eventi-resto.js rovigo/eventi-resto.js vicenza/eventi-resto.js teramo/eventi-resto.js pescara/eventi-resto.js l-aquila/eventi-resto.js chieti/eventi-resto.js salerno/eventi-resto.js caserta/eventi-resto.js avellino/eventi-resto.js rieti/eventi-resto.js latina/eventi-resto.js frosinone/eventi-resto.js vercelli/eventi-resto.js novara/eventi-resto.js cuneo/eventi-resto.js savona/eventi-resto.js la-spezia/eventi-resto.js verbania/eventi-resto.js biella/eventi-resto.js asti/eventi-resto.js alessandria/eventi-resto.js reggio-calabria/eventi-resto.js benevento/eventi-resto.js campobasso/eventi-resto.js viterbo/eventi-resto.js udine/eventi-resto.js pordenone/eventi-resto.js treviso/eventi-resto.js bergamo/eventi-resto.js brescia/eventi-resto.js matera/eventi-resto.js imperia/eventi-resto.js como/eventi-resto.js perugia/eventi-resto.js brindisi/eventi-resto.js sassari/eventi-resto.js arezzo/eventi-resto.js siena/eventi-resto.js livorno/eventi-resto.js pisa/eventi-resto.js varese/eventi-resto.js trieste/eventi-resto.js trento/eventi-resto.js bolzano/eventi-resto.js cagliari/eventi-resto.js padova/eventi-resto.js mantova/eventi-resto.js palermo/eventi-resto.js lecce/eventi-resto.js bari/eventi-resto.js genova/eventi-resto.js venezia/eventi-resto.js napoli/eventi-resto.js verona/eventi-resto.js roma/eventi-resto.js piacenza/eventi-resto.js reggio-emilia/eventi-resto.js parma/eventi-resto.js torino/eventi-resto.js rimini/eventi-resto.js; do [ -e "$f" ] && echo "$f"; done; }
# 3/12/2026: solo i file chiesti che esistono. Prima, se uno mancava (dati/incontri_mo.json, _fc, _fi: città senza
# incontri), «git add» falliva per intero, si aggiungevano solo le impronte e gli incontri restavano fuori: il rebase
# si rifiutava («unstaged changes») e «Incontri automatici» non salvava più dal 30/11.
chiesti() { for f in "$@"; do [ -e "$f" ] && echo "$f" || echo "salva.sh: $f non esiste, saltato" >&2; done; }
# 8/12/2026 (Bari: descrizioni scritte a mano durante il giro perse nel rebase -X theirs): con RIUNISCI (lettura automatica)
# a ogni tentativo si riparte dal ramo com'è adesso e si rifà l'unione a tre vie, poi si salva. Niente lavoro altrui ricoperto.
if [ -n "${RIUNISCI:-}" ]; then
  for i in 1 2 3 4 5; do
    git fetch -q --depth=50 origin "$RAMO" && git reset -q --hard "origin/$RAMO"
    eval "$RIUNISCI"
    python3 scripts/versioni.py
    git add $(chiesti $(cat /tmp/file_da_salvare.txt)) $(fissi)
    if git diff --cached --quiet; then echo "nessuna modifica"; exit 0; fi
    git commit -q -m "$MSG"
    if git push -q origin "HEAD:$RAMO"; then echo "salvato al tentativo $i (unione a tre vie)"; exit 0; fi
    sleep $((5 * i))
  done
  echo "push non riuscito dopo 5 tentativi"; exit 1
fi
git add $(chiesti "$@") $(fissi)
if git diff --cached --quiet; then echo "nessuna modifica"; exit 0; fi
git commit -q -m "$MSG"
for i in 1 2 3 4 5; do
  git fetch -q --depth=50 origin "$RAMO"
  if ! git rebase -q --autostash -X theirs "origin/$RAMO"; then git rebase --abort; sleep 10; continue; fi
  python3 scripts/versioni.py
  git add $(fissi)
  git diff --cached --quiet || git commit -q --amend --no-edit
  if git push -q origin "HEAD:$RAMO"; then echo "salvato al tentativo $i"; exit 0; fi
  sleep $((5 * i))
done
echo "push non riuscito dopo 5 tentativi"; exit 1
