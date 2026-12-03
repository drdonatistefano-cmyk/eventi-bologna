"""Prova del passo della Verifica sui nostri siti (3/12/2026, limite «Rastrellamenti» di Cloudflare: 50 in 10 s).
Con 10 fili insieme, le richieste a uno stesso nostro sito restano a una ogni PASSO secondi (sotto 50 in 10 s); i siti
degli altri non aspettano; un 429 su un nostro sito si riprova una volta invece di contare come pagina rotta."""
import concurrent.futures as cf, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("VER_SOLO", "")
import verifica as V

ok = True
def guarda(c, cosa):
    global ok
    print(("ok  " if c else "NO  ") + cosa); ok = ok and c

V._RITMO.clear()
tempi = []
def finta(u):
    V.a_passo(u); tempi.append(time.time())
with cf.ThreadPoolExecutor(10) as ex:
    list(ex.map(finta, ["https://achplaces.com/luogo/x%d/" % i for i in range(16)]))
tempi.sort(); durata = tempi[-1] - tempi[0]
guarda(durata >= 15 * V.PASSO * 0.95, f"16 richieste a Places con 10 fili: {durata:.1f} s, una ogni {V.PASSO} s")
guarda(10 / V.PASSO <= 45, f"al massimo {10 / V.PASSO:.0f} richieste in 10 secondi per sito (limite 50)")
t = time.time(); guarda(V.a_passo("https://www.ticketone.it/x") is False and time.time() - t < 0.05, "i siti degli altri non aspettano")
guarda(V.a_passo("https://www.achdishes.com/") is True, "www. dei nostri siti conta come il sito")

class R:
    def __init__(s, c): s.status_code = c
    def close(s): pass
risposte = [429, 200]
orig_req, orig_sleep = V.requests.request, V.time.sleep
V.requests.request = lambda *a, **k: R(risposte.pop(0))
V.time.sleep = lambda x: None
guarda(V.stato("https://achevents.com/milano/") == 200, "429 su un nostro sito: si aspetta e si riprova, poi 200")
risposte[:] = [429, 429]
guarda(V.stato("https://achevents.com/milano/") == 429, "429 due volte: resta 429 (nessun giro infinito)")
risposte[:] = [429]
guarda(V.stato("https://www.ticketone.it/x") == 429, "429 di un sito degli altri: nessun nuovo tentativo")
V.requests.request, V.time.sleep = orig_req, orig_sleep
print("prova_verifica_passo:", "TUTTO OK" if ok else "FALLITA"); sys.exit(0 if ok else 1)
