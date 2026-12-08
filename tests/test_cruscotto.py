"""Test di cruscotto: archivi coerenti, ricerca, prototipo generato e valido."""
import csv
import json
import subprocess
import sys
import unittest
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
SKILL = RADICE / "skills" / "cruscotto"
sys.path.insert(0, str(SKILL / "scripts"))

import cerca  # noqa: E402
import scheletro  # noqa: E402


def leggi(nome):
    with open(SKILL / "dati" / f"{nome}.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


class Archivi(unittest.TestCase):
    def test_flussi_chiusi(self):
        """Ogni stato successivo esiste nello stesso flusso, e ogni tono è tra quelli previsti."""
        righe = leggi("stati")
        for r in righe:
            self.assertIn(r["tono"], {"neutro", "informazione", "successo", "attenzione", "errore"}, r)
            nomi = {x["stato"] for x in righe if x["flusso"] == r["flusso"]}
            for s in filter(None, (x.strip() for x in r["successivi"].split(";"))):
                self.assertIn(s, nomi, f"{r['flusso']}: {r['stato']} → {s}")

    def test_kpi_completi(self):
        for k in leggi("kpi"):
            self.assertTrue(all(v.strip() for v in k.values()), k)

    def test_componenti_completi(self):
        for c in leggi("componenti"):
            self.assertTrue(all(v.strip() for v in c.values()), c["componente"])


class Ricerca(unittest.TestCase):
    def test_componenti(self):
        nomi = [c["componente"] for c in cerca.componenti("tabella con filtri")]
        self.assertTrue({"Tabella dati", "Filtri"} & set(nomi), nomi)

    def test_kpi_e_flussi(self):
        self.assertTrue(any(k["kpi"] == "Articoli sotto scorta" for k in cerca.kpi("magazzino")))
        stati = cerca.flusso("ordine cliente")
        self.assertEqual(stati[0]["stato"], "Bozza")
        self.assertIn("stateDiagram-v2", cerca.mermaid(stati))


class Scheletro(unittest.TestCase):
    def test_esempi_validi_e_generati(self):
        for nome in ("magazzino", "ordini"):
            spec = json.loads((RADICE / "esempi" / f"{nome}.json").read_text(encoding="utf-8"))
            self.assertEqual(scheletro.valida(spec), [], nome)
            pagina = scheletro.genera(spec)
            self.assertIn('<html lang="it">', pagina)
            self.assertNotIn("__SPEC__", pagina)
            self.assertIn(spec["titolo"], pagina)

    def test_specifica_sbagliata(self):
        errori = scheletro.valida({"titolo": "X", "entita": "x", "campi": [{"nome": "a", "tipo": "colore"}], "righe": []})
        testo = " ".join(errori)
        self.assertIn("tipo «colore»", testo)
        self.assertIn("identita", testo)

    def test_riga_di_comando(self):
        r = subprocess.run([sys.executable, str(SKILL / "scripts" / "scheletro.py"), str(RADICE / "esempi" / "ordini.json"), "--scuro"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('class="scuro"', r.stdout)

    def test_nessuna_iniezione_dai_dati(self):
        spec = {"titolo": "T", "entita": "x", "campi": [{"nome": "a", "etichetta": "A", "tipo": "testo", "identita": True}],
                "righe": [{"a": "</script><script>alert(1)</script>"}]}
        self.assertNotIn("</script><script>alert(1)", scheletro.genera(spec))


if __name__ == "__main__":
    unittest.main()
