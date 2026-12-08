---
name: cruscotto
description: "Progetta e costruisce le interfacce dei gestionali su misura per le PMI italiane: magazzino, ordini, preventivi, fatture, officina, CRM, prenotazioni, dashboard. Archivi di componenti (tabelle, filtri, moduli, dettaglio, stati, stampa), numeri chiave per tipo di gestionale con formule, flussi di stato con diagramma, formati italiani (euro, date, P.IVA, IVA, CSV per Excel). Da una descrizione dei dati genera un prototipo navigabile da mostrare al cliente. Usala quando costruisci o rivedi un gestionale, un pannello di amministrazione, una dashboard o qualsiasi schermata in cui qualcuno lavora ogni giorno con elenchi e moduli."
license: MIT
metadata:
  author: Alessio Di Como
  version: "1.0.0"
---

# Cruscotto

Un gestionale non si guarda: si usa, otto ore al giorno. Il suo design si misura in **secondi risparmiati e errori evitati**, non in effetto sorpresa. Il carattere sta nella precisione: una tabella che si legge al volo, uno stato che dice subito che cosa fare, un numero che porta dritto all'elenco che lo compone.

## Prima di disegnare

1. **Chi lo usa, dove, quanto.** Il magazziniere col palmare tra gli scaffali, la segretaria alla scrivania con due monitor, il titolare dal telefono la sera. Ogni ruolo ha una prima schermata diversa.
2. **Qual è il lavoro del giorno.** La prima schermata risponde a «che cosa devo fare adesso?» (ordini da evadere, articoli da riordinare, clienti da richiamare), non a «come stanno andando le cose?». I grafici vengono dopo.
3. **Quali dati e quali stati.** Elenca le entità (articolo, ordine, cliente) e il ciclo di vita di ognuna. Parti dai flussi già pronti:
   ```bash
   python3 scripts/cerca.py --elenco flussi
   python3 scripts/cerca.py --flusso "ordine cliente"     # stati, toni, azioni, diagramma Mermaid
   ```
4. **Quali numeri contano.** Solo quelli che portano a un'azione:
   ```bash
   python3 scripts/cerca.py --kpi magazzino               # formule, perché, come mostrarli, confronto
   ```

`scripts/` è nella cartella di questa skill.

## Prototipo in un minuto

Prima di scrivere il gestionale vero, fai vedere al cliente come lavorerà. Scrivi la specifica dei dati (vedi `esempi/` nel repository) e genera la pagina:

```bash
python3 scripts/scheletro.py magazzino.json > magazzino.html
python3 scripts/scheletro.py ordini.json --scuro > ordini.html
```

Ottieni un solo file HTML senza dipendenze: numeri chiave cliccabili, ricerca (tasto `/`), filtri con etichette rimovibili, ordinamento, evidenza (sotto scorta, in ritardo), etichette di stato coerenti con i flussi, dettaglio laterale (`J`/`K`, Invio, Esc, collegamento diretto `#codice`), esportazione CSV per Excel italiano. Con dati di esempio plausibili il cliente capisce in cinque minuti quello che in una riunione non si capisce in un'ora.

## Componenti

```bash
python3 scripts/cerca.py "tabella con filtri e azioni di massa"
```

Archivio in `dati/componenti.csv`: tabella dati, filtri, selezione multipla, lista e dettaglio, modulo, etichetta di stato, numero chiave, grafico, ricerca globale, coda di lavoro, movimenti di magazzino, stampa e documenti, scorciatoie, permessi. Ogni voce ha quando usarlo, regole ed errori.

## Regole del gestionale

1. **Densità giusta**: righe da 40px (32 in modalità compatta), testo 14px, niente card dove serve una tabella.
2. **I numeri si allineano a destra** con cifre tabellari e formato italiano (1.234,56 €).
3. **Ogni numero chiave è un link** all'elenco filtrato che lo compone, e ogni variazione dice rispetto a che cosa.
4. **Gli stati hanno parole e toni fissi** in tutta l'app: stessa parola, stesso colore, sempre con il testo.
5. **La giacenza si calcola dai movimenti**, non si scrive a mano. Ogni rettifica ha causale, utente e data.
6. **Niente si perde**: avviso se si esce con modifiche non salvate, annulla dopo le azioni di massa, cestino prima dell'eliminazione definitiva.
7. **Tastiera prima del mouse** per chi lavora tutto il giorno: `/` cerca, `N` nuovo, `J`/`K` scorre, `Esc` chiude.
8. **Documenti in regola**: PDF con ragione sociale e P.IVA, CSV che Excel italiano apre bene. Vedi [riferimenti/formati-italiani.md](riferimenti/formati-italiani.md).
9. **Il telefono è per consultare e approvare**, la scrivania per inserire. Progetta le due cose diverse.
10. **Vuoti, errori, caricamenti** progettati come le schermate piene.

## Riferimenti

- [riferimenti/prima-schermata.md](riferimenti/prima-schermata.md): coda di lavoro, numeri chiave, grafici
- [riferimenti/tabelle-e-moduli.md](riferimenti/tabelle-e-moduli.md): misure, comportamenti, casi limite
- [riferimenti/magazzino-e-ordini.md](riferimenti/magazzino-e-ordini.md): modello dei dati, movimenti, inventario, evasione
- [riferimenti/formati-italiani.md](riferimenti/formati-italiani.md): euro, date, P.IVA e codice fiscale, IVA, DDT, FatturaPA, CSV

Per il sito vetrina dell'azienda usa `bottega`; per una critica con punteggio `sartoria`; per togliere l'aspetto generato `senzafronzoli`.
