"""Prova (3/12/2026) di incontri_auto.prima_sede: dagli incontri che culturabologna segna «Luoghi vari» prende la prima
sede vera scritta nel «Dove», senza indirizzo. Uso: python3 scripts/prova_prima_sede.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import incontri_auto as A  # noqa: E402

CASI = [
    ("@ Libreria Coop Ambasciatori Via degli Orefici, 19, 40100 Bologna\n@ Libreria Coop Zanichelli piazza Galvani1/h Bologna",
     "Libreria Coop Ambasciatori"),
    ("VI EDIZIONE. @ Istituto Penale per i Minorenni di Bologna @ Biblioteca Salaborsa | Auditorium Enzo Biagi Storie",
     "Istituto Penale per i Minorenni di Bologna"),
    ("@ Bologna, luoghi vari", ""),
    ("@ Libreria Libraccio piazza dei Martiri, Bologna", "Libreria Libraccio"),
    ("", ""),
]


def main():
    errori = [f"{d!r} → {A.prima_sede(d)!r} (atteso {a!r})" for d, a in CASI if A.prima_sede(d) != a]
    if errori:
        print("prova_prima_sede: FALLITA\n- " + "\n- ".join(errori)); sys.exit(1)
    print(f"prova_prima_sede: riuscita ({len(CASI)} casi)")


if __name__ == "__main__":
    main()
