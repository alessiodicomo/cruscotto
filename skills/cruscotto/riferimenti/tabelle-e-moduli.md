# Tabelle e moduli

## Tabella
- **Colonne**: prima l'identità (codice o nome, cliccabile), poi quello che si confronta, in fondo date e responsabili. 6-8 colonne visibili; le altre nel dettaglio o in «Colonne» configurabili.
- **Misure**: righe 40px (comoda) o 32px (compatta, scelta dall'utente); padding orizzontale 12px; intestazione fissa allo scorrimento.
- **Allineamento**: testo a sinistra, numeri e importi a destra, stati e icone al centro solo se la colonna è stretta.
- **Ordinamento**: sulle colonne che si confrontano; freccia sull'intestazione attiva; `aria-sort`.
- **Testo lungo**: tronca con i puntini e mostra il testo intero al passaggio o nel dettaglio; mai a capo su tre righe.
- **Molte righe**: paginazione da 50 o scorrimento con caricamento progressivo; il totale sempre visibile («312 ordini», «24 di 312»).
- **Selezione**: casella in prima colonna, barra delle azioni con il numero selezionato, «Seleziona tutti i 312» quando la selezione supera la pagina.
- **Vuoto**: dì perché è vuoto (nessun dato, o filtro troppo stretto) e che cosa fare.
- **Telefono**: la tabella diventa elenco di schede con 2-3 dati per voce, oppure scorre in orizzontale con la prima colonna fissa.

## Modulo
- Una colonna. Etichetta sopra il campo. Gruppi con un titolo («Dati fiscali», «Consegna»).
- Larghezza del campo proporzionata al contenuto (CAP stretto, indirizzo largo).
- Obbligatori: segnati a parole («facoltativo» sui pochi facoltativi è spesso più chiaro).
- Validazione all'uscita dal campo, messaggio sotto il campo che dice come correggere. Al salvataggio, riepilogo in alto con link ai campi.
- Valori predefiniti intelligenti: data di oggi, ultimo fornitore usato, aliquota IVA 22%.
- Salva: pulsante primario in basso a destra, anche con Ctrl/Cmd+S. Annulla: secondario. Avviso se si esce con modifiche.
- Campi italiani: P.IVA e codice fiscale con controllo del carattere di controllo, CAP a 5 cifre, provincia come sigla, IBAN con controllo, telefono con prefisso facoltativo. Vedi [formati-italiani.md](formati-italiani.md).

## Righe di documento (ordini, preventivi, fatture)
- Tabella modificabile: articolo (ricerca mentre scrivi), quantità, prezzo, sconto, IVA, totale riga.
- Tab va al campo successivo, Invio aggiunge una riga, i totali si aggiornano subito.
- Totali in basso a destra: imponibile per aliquota, IVA, totale documento.
