# Formati italiani

## Numeri e valute
- Migliaia con il punto, decimali con la virgola: `1.234,56 €`. Il simbolo dell'euro dopo il numero, con uno spazio.
- In tabella raggruppa anche le migliaia a 4 cifre (`1.300,70`), così le colonne si allineano: `Intl.NumberFormat('it-IT', { style: 'currency', currency: 'EUR', useGrouping: 'always' })`.
- Percentuali: `22%` senza spazio (uso comune), `+12% rispetto a novembre`.
- Quantità con unità: `12 pz`, `2,5 kg`, `30 m` (spazio non separabile tra numero e unità).

## Date e ore
- In tabella: `8 dic 2026` oppure `08/12/2026`; scegline uno per tutta l'app. Ore: `14:30`.
- Giorni della settimana e mesi in minuscolo: lunedì, dicembre.
- Relative solo per il recente: «oggi», «ieri», «3 giorni fa»; oltre la settimana, la data.

## Identificativi
- **Partita IVA**: 11 cifre, l'ultima è un carattere di controllo (algoritmo di Luhn modificato). Controllala nel modulo.
- **Codice fiscale** delle persone: 16 caratteri alfanumerici con carattere di controllo finale; per le società coincide in genere con la P.IVA (11 cifre).
- **Codice destinatario SDI**: 7 caratteri (6 per la PA, codice univoco ufficio); in alternativa la PEC. `0000000` se il cliente non ne ha uno.
- **CAP** 5 cifre, **provincia** sigla di 2 lettere, **IBAN** italiano 27 caratteri con controllo.

## IVA
Aliquote ordinarie: 22%, 10%, 5%, 4%. Operazioni non imponibili, esenti o fuori campo hanno la loro **natura** (codici N1-N7 della fattura elettronica) e serve indicarla. Il gestionale propone l'aliquota dell'articolo e la lascia cambiare riga per riga.

## Documenti
- **DDT** (documento di trasporto): numero e data, mittente e destinatario, causale del trasporto, descrizione e quantità dei beni, colli, peso se serve, vettore.
- **Fattura elettronica** (FatturaPA, XML) inviata allo SDI: il gestionale mostra l'esito (consegnata, scartata con il motivo, mancata consegna). Uno scarto si corregge e si reinvia entro 5 giorni.
- **Intestazione** di ogni PDF: ragione sociale, indirizzo, P.IVA, codice fiscale se diverso, REA e capitale sociale per le società.

## CSV per Excel italiano
Excel in italiano si aspetta il **punto e virgola** come separatore e la **virgola** come decimale. Scrivi UTF-8 con BOM (`﻿` in testa) per gli accenti, e un nome file con la data (`ordini-2026-12-08.csv`).
