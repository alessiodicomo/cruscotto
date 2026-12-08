# Cruscotto

**Interfacce per i gestionali su misura delle PMI italiane: magazzino, ordini, preventivi, fatture, officina, CRM, dashboard. Skill per Claude Code e gli altri agenti.**

Un gestionale non si guarda: si usa otto ore al giorno. Cruscotto insegna all'agente a progettarlo così: la prima schermata dice che cosa fare adesso, ogni numero porta all'elenco che lo compone, gli stati hanno sempre la stessa parola e lo stesso colore, la giacenza si calcola dai movimenti, il CSV si apre bene in Excel italiano.

E da una descrizione dei dati genera in un secondo un **prototipo navigabile** da mostrare al cliente prima di scrivere il gestionale vero.

![Prototipo di magazzino generato da cruscotto: numeri chiave, filtri, articoli sotto scorta in evidenza, dettaglio laterale](assets/magazzino.png)

[English below](#english)

## Che cosa c'è dentro

| Archivio | Contenuto |
|---|---|
| [Componenti](skills/cruscotto/dati/componenti.csv) | 14 schemi: tabella dati, filtri, selezione multipla, lista e dettaglio, modulo, etichetta di stato, numero chiave, grafico, ricerca globale, coda di lavoro, movimenti di magazzino, stampa e documenti, scorciatoie, permessi |
| [Numeri chiave](skills/cruscotto/dati/kpi.csv) | 26 KPI per magazzino, ordini, vendite, officina, ristorazione, ospitalità, studi professionali, CRM: formula, perché conta, come mostrarlo, con che cosa confrontarlo |
| [Flussi di stato](skills/cruscotto/dati/stati.csv) | Ordine cliente, preventivo, fattura elettronica (con esiti SDI), riparazione: stati, toni, azioni, passaggi; i test controllano che ogni flusso sia chiuso |
| [Riferimenti](skills/cruscotto/riferimenti/) | prima schermata, tabelle e moduli, modello dei dati di magazzino e ordini, formati italiani (euro, date, P.IVA, codice fiscale, IVA e nature, DDT, FatturaPA, CSV) |

## Prototipo in un secondo

```bash
python3 skills/cruscotto/scripts/scheletro.py esempi/magazzino.json > magazzino.html
python3 skills/cruscotto/scripts/scheletro.py esempi/ordini.json --scuro > ordini.html
```

Un solo file HTML, nessuna dipendenza: numeri chiave cliccabili, ricerca (`/`), filtri con etichette rimovibili, ordinamento, evidenza (sotto scorta, in ritardo), stati con i colori dei flussi, dettaglio laterale (`J`/`K`, Invio, Esc, collegamento diretto `#ART-1007`), esportazione CSV con punto e virgola e BOM, formati italiani con `Intl`. I valori dei dati sono sempre trattati come testo: niente HTML iniettato dai dati.

![Prototipo di ordini in tema scuro: ordini in ritardo evidenziati, stati colorati per flusso](assets/ordini.png)

Specifiche d'esempio: [magazzino.json](esempi/magazzino.json), [ordini.json](esempi/ordini.json). Pagine generate: [magazzino.html](esempi/magazzino.html), [ordini.html](esempi/ordini.html) (scaricale e aprile nel browser).

## Ricerca

```bash
python3 skills/cruscotto/scripts/cerca.py "tabella con filtri e azioni di massa"
python3 skills/cruscotto/scripts/cerca.py --kpi magazzino
python3 skills/cruscotto/scripts/cerca.py --flusso "ordine cliente"     # con diagramma Mermaid
```

```mermaid
stateDiagram-v2
    [*] --> Bozza
    Bozza --> Confermato
    Confermato --> In_preparazione
    Confermato --> Annullato
    In_preparazione --> Pronto
    In_preparazione --> Sospeso
    Sospeso --> In_preparazione
    Sospeso --> Annullato
    Pronto --> Spedito
    Pronto --> Consegnato
    Spedito --> Consegnato
    Spedito --> Reso
    Consegnato --> Fatturato
    Consegnato --> Reso
    Fatturato --> Chiuso
    Reso --> Chiuso
    Annullato --> [*]
    Chiuso --> [*]
    In_preparazione : In preparazione
```

## Installazione

```bash
claude plugin marketplace add alessiodicomo/cruscotto
claude plugin install cruscotto@cruscotto
```

Poi apri una nuova sessione. Per altri agenti copia `skills/cruscotto` nella cartella delle skill. Gli script richiedono solo Python 3.10+.

## Sviluppo

```bash
python3 -m unittest discover -s tests -v
```

## Skill della stessa famiglia

- [bottega](https://github.com/alessiodicomo/bottega): archivio di design per i siti delle attività italiane
- [sartoria](https://github.com/alessiodicomo/sartoria): critica e rifinitura su misura di un'interfaccia
- [senzafronzoli](https://github.com/alessiodicomo/senzafronzoli): toglie l'aspetto «fatto con l'AI» da interfacce e testi italiani

## Licenza

MIT. Le note su IVA, DDT e fattura elettronica sono un promemoria tecnico, non consulenza fiscale.

---

## English

**Cruscotto** ("dashboard") is an agent skill for designing back-office software for Italian small businesses: inventory, orders, quotes, e-invoices, repair shops, CRM. It ships searchable archives of UI patterns, 26 KPIs with formulas, closed state machines (order, quote, Italian e-invoice with SDI outcomes, repair) with Mermaid output, Italian formats (currency, dates, VAT/fiscal codes, VAT natures, delivery notes, Excel-friendly CSV), and a generator that turns a JSON data description into a single-file, dependency-free clickable prototype (KPIs, search, filters, sorting, highlighting, status badges, side panel, keyboard navigation, CSV export). Install with `claude plugin marketplace add alessiodicomo/cruscotto` and `claude plugin install cruscotto@cruscotto`.
