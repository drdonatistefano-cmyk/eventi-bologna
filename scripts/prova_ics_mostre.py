"""Prova (15/12/2026) di regole_auto.ics_mostre: dal calendario ICS di un museo restano le mostre (lunghe o «mostra»)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regole_auto as RA  # noqa: E402
ics = """BEGIN:VCALENDAR
BEGIN:VEVENT
DTSTART;VALUE=DATE:20261201
DTEND;VALUE=DATE:20270111
SUMMARY:Dadamaino. Il movimento delle cose
END:VEVENT
BEGIN:VEVENT
DTSTART;TZID=Europe/Rome:20261218T180000
DTEND;TZID=Europe/Rome:20261218T200000
SUMMARY:Incontro con l'artista
END:VEVENT
BEGIN:VEVENT
DTSTART;TZID=Europe/Rome:20261219T100000
DTEND;TZID=Europe/Rome:20261219T130000
SUMMARY:Inaugurazione della mostra\\, Sculture
END:VEVENT
BEGIN:VEVENT
DTSTART;VALUE=DATE:20260101
DTEND;VALUE=DATE:20260301
SUMMARY:Mostra già chiusa
END:VEVENT
END:VCALENDAR"""
r = RA.ics_mostre(ics, "2026-12-15")
assert r == [{"titolo": "Dadamaino. Il movimento delle cose", "inizio": "2026-12-01", "fine": "2027-01-10"}], r   # l'inaugurazione (un giorno) no
assert RA.ics_mostre("", "2026-12-15") == []
print("prova_ics_mostre: riuscita")
