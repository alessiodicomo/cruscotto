# Flusso · Ordine cliente

| Stato | Tono | Significato | Azioni | Va in |
|---|---|---|---|---|
| **Bozza** | neutro | In preparazione e non ancora inviato | Modifica; Conferma; Elimina | Confermato |
| **Confermato** | informazione | Accettato e da preparare | Prepara; Annulla | In preparazione; Annullato |
| **In preparazione** | informazione | Si stanno prelevando gli articoli | Segna pronto; Segnala mancanza | Pronto; Sospeso |
| **Sospeso** | attenzione | Manca qualcosa: serve una decisione | Riprendi; Annulla | In preparazione; Annullato |
| **Pronto** | informazione | Imballato e in attesa del corriere o del ritiro | Spedisci; Consegna al banco | Spedito; Consegnato |
| **Spedito** | informazione | Affidato al corriere | Segna consegnato; Apri reso | Consegnato; Reso |
| **Consegnato** | successo | Arrivato al cliente | Emetti fattura; Apri reso | Fatturato; Reso |
| **Fatturato** | successo | Fattura emessa | Registra incasso | Chiuso |
| **Annullato** | neutro | Non verrà evaso | Duplica | fine |
| **Reso** | attenzione | Merce tornata o in rientro | Rimetti a magazzino; Emetti nota di credito | Chiuso |
| **Chiuso** | successo | Pagato e archiviato | Duplica | fine |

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
    Annullato --> [*]
    Reso --> Chiuso
    Chiuso --> [*]
    In_preparazione : In preparazione
```

I toni diventano colori tenui di fondo con testo scuro: neutro, informazione, successo, attenzione, errore.
