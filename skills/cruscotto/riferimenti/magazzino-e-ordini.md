# Magazzino e ordini: il modello che regge

## Entità minime
| Entità | Campi chiave |
|---|---|
| Articolo | codice, descrizione, unità di misura, categoria, fornitore abituale, costo, prezzo, aliquota IVA, scorta minima, codice a barre |
| Magazzino / ubicazione | sede, scaffale, ripiano |
| Movimento | data, articolo, ubicazione, quantità (+/−), causale, documento collegato, utente |
| Lotto / seriale | se l'articolo li richiede: scadenze, tracciabilità |
| Cliente / fornitore | ragione sociale, P.IVA, codice fiscale, codice destinatario o PEC, indirizzi, condizioni di pagamento |
| Ordine cliente | numero, data, cliente, righe, stato, consegna promessa |
| Ordine fornitore | numero, fornitore, righe, consegna attesa |
| DDT | numero, data, causale del trasporto, righe, colli, peso, vettore |
| Fattura | numero, data, righe o DDT collegati, scadenze, esito SDI |

## Regole
- **Giacenza = somma dei movimenti.** Nessun campo «giacenza» da modificare a mano. Un inventario è una serie di movimenti di rettifica con causale.
- **Causali chiare**: carico da fornitore, scarico per vendita, reso cliente, reso a fornitore, trasferimento, rettifica inventario, uso interno.
- **Impegnato e disponibile**: disponibile = giacenza − impegnato dagli ordini confermati. Si mostra il disponibile, non solo la giacenza.
- **Sotto scorta**: disponibile ≤ scorta minima → proposta d'ordine al fornitore abituale, con quantità suggerita.
- **Costo medio ponderato** aggiornato a ogni carico; valore di magazzino = giacenza × costo medio.
- **Evasione parziale**: un ordine può essere spedito in più DDT; ogni riga sa quanto è già evaso.
- **Tracciabilità**: dal DDT si risale all'ordine, dall'ordine al preventivo, dalla fattura ai DDT.

## Flussi
Gli stati dell'ordine cliente, del preventivo, della fattura e della riparazione sono in `dati/stati.csv`, con tono, azioni e passaggi possibili. `scripts/cerca.py --flusso <nome>` li stampa con il diagramma.

## Schermate tipiche
- **Articoli**: tabella con giacenza, disponibile, scorta minima evidenziata; dettaglio con gli ultimi movimenti.
- **Da ordinare**: articoli sotto scorta raggruppati per fornitore, con «Crea ordine fornitore».
- **Ordini da evadere**: coda per data di consegna promessa, in ritardo in cima.
- **Prelievo**: lista per ubicazione (percorso tra gli scaffali), conferma riga per riga, lettore di codici a barre.
- **Inventario**: conteggio per ubicazione, differenze evidenziate, conferma che genera le rettifiche.
