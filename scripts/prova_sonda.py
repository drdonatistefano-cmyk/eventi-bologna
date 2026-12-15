"""Prova (15/12/2026) di scripts/sonda.py: il «gettone» di sicurezza si legge in tutti e due gli ordini degli attributi."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sonda  # noqa: E402
assert sonda.gettone('<input name="_token" type="hidden" value="abc123">') == "abc123"
assert sonda.gettone('<input type="hidden" value="xyz" name="_token">') == "xyz"
assert sonda.gettone("<form></form>") == ""
print("prova_sonda: riuscita")
