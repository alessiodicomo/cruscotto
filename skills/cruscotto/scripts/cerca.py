#!/usr/bin/env python3
"""Cruscotto · cerca: componenti, numeri chiave e flussi di stato per i gestionali.

Uso:
    python3 cerca.py "tabella con filtri"                 # componenti adatti
    python3 cerca.py --kpi magazzino                      # numeri chiave per tipo di gestionale
    python3 cerca.py --flusso "ordine cliente"            # stati, azioni e diagramma Mermaid
    python3 cerca.py --elenco componenti|kpi|flussi

Solo libreria standard.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
import unicodedata
from pathlib import Path

DATI = Path(__file__).resolve().parent.parent / "dati"


def carica(nome: str) -> list[dict[str, str]]:
    with open(DATI / f"{nome}.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def parole(t: str) -> set[str]:
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return {p[:6] for p in re.findall(r"[a-z0-9]+", t) if len(p) > 2}


def simile(a: str, b: str) -> bool:
    return bool(parole(a) & parole(b))


def componenti(richiesta: str, n: int = 3) -> list[dict[str, str]]:
    q = parole(richiesta)
    voti = []
    for c in carica("componenti"):
        forti = parole(c["componente"] + " " + c["parole_chiave"])
        s = 3 * len(q & forti) + len(q & parole(c["quando"]))
        if s:
            voti.append((s, c))
    return [c for _, c in sorted(voti, key=lambda x: -x[0])[:n]]


def kpi(gestionale: str) -> list[dict[str, str]]:
    return [k for k in carica("kpi") if simile(gestionale, k["gestionale"])]


def flusso(nome: str) -> list[dict[str, str]]:
    righe = carica("stati")
    flussi = {r["flusso"] for r in righe}
    scelto = next((f for f in flussi if simile(nome, f)), None)
    return [r for r in righe if r["flusso"] == scelto]


def mermaid(stati: list[dict[str, str]]) -> str:
    def id_(s: str) -> str:
        return re.sub(r"\W", "_", s)

    out = ["stateDiagram-v2", f"    [*] --> {id_(stati[0]['stato'])}"]
    for s in stati:
        for dopo in filter(None, (x.strip() for x in s["successivi"].split(";"))):
            out.append(f"    {id_(s['stato'])} --> {id_(dopo)}")
        if not s["successivi"].strip():
            out.append(f"    {id_(s['stato'])} --> [*]")
    for s in stati:
        if id_(s["stato"]) != s["stato"]:
            out.append(f"    {id_(s['stato'])} : {s['stato']}")
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("richiesta", nargs="?", help="che cosa devi costruire, in parole libere")
    ap.add_argument("--kpi", metavar="GESTIONALE", help="numeri chiave per tipo: magazzino, ordini, vendite, officina...")
    ap.add_argument("--flusso", metavar="NOME", help="ordine cliente, preventivo, fattura, riparazione")
    ap.add_argument("--elenco", choices=["componenti", "kpi", "flussi"])
    a = ap.parse_args()

    if a.elenco == "componenti":
        print("\n".join(c["componente"] for c in carica("componenti")))
    elif a.elenco == "kpi":
        print("\n".join(sorted({k["gestionale"] for k in carica("kpi")})))
    elif a.elenco == "flussi":
        print("\n".join(sorted({s["flusso"] for s in carica("stati")})))
    elif a.kpi:
        ris = kpi(a.kpi)
        if not ris:
            print("Nessun gestionale con quel nome. Vedi --elenco kpi.")
            return 1
        print(f"# Numeri chiave · {ris[0]['gestionale']}\n\n| Numero | Formula | Perché | Come mostrarlo | Confronto |\n|---|---|---|---|---|")
        for k in ris:
            print(f"| **{k['kpi']}** | {k['formula']} | {k['perche']} | {k['grafico']} | {k['riferimento']} |")
        print("\nOgni numero porta all'elenco filtrato che lo compone. Ogni variazione dice rispetto a che cosa.")
    elif a.flusso:
        stati = flusso(a.flusso)
        if not stati:
            print("Flusso sconosciuto. Vedi --elenco flussi.")
            return 1
        print(f"# Flusso · {stati[0]['flusso']}\n\n| Stato | Tono | Significato | Azioni | Va in |\n|---|---|---|---|---|")
        for s in stati:
            print(f"| **{s['stato']}** | {s['tono']} | {s['significato']} | {s['azioni']} | {s['successivi'] or 'fine'} |")
        print("\n```mermaid\n" + mermaid(stati) + "\n```")
        print("\nI toni diventano colori tenui di fondo con testo scuro: neutro, informazione, successo, attenzione, errore.")
    elif a.richiesta:
        ris = componenti(a.richiesta)
        if not ris:
            print("Nessun componente trovato. Vedi --elenco componenti.")
            return 1
        for c in ris:
            print(f"## {c['componente']}\n**Quando:** {c['quando']}\n\n**Regole:** {c['regole']}\n\n**Errori:** {c['errori']}\n")
    else:
        ap.print_help()
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
