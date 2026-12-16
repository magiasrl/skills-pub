# Consuntivi Oracle in Magia

## Connessione e ambito

Apri SQLcl con `sql /nolog` e usa `CONNECT -name <connessione>` con l'alias del profilo. Prima di ogni accesso ai dati confronta `USER` e `SYS_CONTEXT('USERENV','SERVICE_NAME')` con `utente_db` e `servizio`. In caso di discordanza fermati e risolvi la connessione. Qualifica gli oggetti con lo schema verificato e applica i filtri di società e divisione. Distingui l'account Oracle dall'operatore ERP destinatario.

In caso di credenziali scadute segui solo il [passaggio SQLcl](configurazione.md#oracle-e-operatore). Tieni le credenziali fuori da chat, script, log e repository. Per l'ispezione apri una transazione con `SET TRANSACTION READ ONLY` e chiudila con `EXIT ROLLBACK`.

## Ticket e foglie

- Cerca il numero `DPM…` in `ZZ_RIPARAZIONE.RMA` e confrontalo con `MCP_ATTIVITA.CHIAVE` a parità di `SOCIETA_ID` e `DIVISIONE_ID`. Una foglia non ha figli con `MCP_P_ATT_ID` uguale al suo ID.
- Verifica l'unicità della corrispondenza, il cliente e la gerarchia. Per disambiguare usa `FAILUREDESCRIPTION`, `ZZ_VIEW_TICKET` o le note collegate. Per sviluppo, analisi e riunioni verifica la foglia del progetto e la sua validità per l'operatore. Una foglia personale di un collega può indicare il ramo da esplorare.
- `ZZ_RIPARAZIONE_LOG_ID` identifica una voce di log. Non valorizzarlo con il numero del ticket. Per le registrazioni manuali prive di log, lascialo nullo se previsto dallo schema.

## Tempi e tipi di attività

In `MCP_AVANZAMENTO` seleziona i consuntivi con `FLAG_TIPO='A'` e leggi i minuti da `IMPEGNATO`. Escludi pianificazioni (`P`) e stime (`S`). Filtra per società, divisione, operatore e intervallo mensile. Rileggi anche le giornate che un prospetto precedente dava per vuote.

Controlla i codici in `MCP_TIPO_ATTIVITA` per la società e la divisione selezionate. Verifica anche i codici indicati dall'utente e segnala eventuali incongruenze. Queste associazioni sono esempi da verificare nel profilo in uso.

| Codice | Impiego |
| --- | --- |
| `12` | Consulenza o analisi |
| `32` | Sviluppo standard |
| `39` | Correzioni |
| `61` | Riunioni |
| `62` | Assistenza hot-line |
| `80` | Assenze |

Nel saldo includi anche i consuntivi di tipo `99` e le assenze già registrate se previsti dal profilo. Classifica ogni voce in base all'anagrafica locale e conteggiala una sola volta.

## Preparazione delle INSERT

Qualifica gli oggetti con lo schema verificato ed elenca esplicitamente le colonne. Per `MCP_AVANZAMENTO` usa `MCP_AVANZAMENTO_SEQ.NEXTVAL`, la data lavorata come `DATE 'YYYY-MM-DD'`, operatore, società, divisione, foglia, tipo, `FLAG_TIPO='A'`, minuti in `IMPEGNATO` e una nota breve. Usa parametri bind per i valori forniti dall'utente quando possibile.

Controlla i vincoli e i precedenti della stessa tipologia prima di applicare valori come `RESIDUO=0`, `FLAG_ESTERNA='N'` e `FLAG_GESTITO='N'`. Per `PRODOTTO` verifica la percentuale del tipo e i precedenti sulla foglia. In alcuni profili il tipo `12` riporta i minuti anche in `PRODOTTO`, mentre `32`, `39`, `61` e `62` usano zero.

Per una nuova foglia richiesta, verifica il padre e l'assenza di una foglia equivalente. Ricava società, divisione e cliente dal padre. Usa `MCP_ATTIVITA_SEQ.NEXTVAL`, il formato locale della chiave, il livello del padre più uno e la data di creazione effettiva. Verifica le lunghezze di `DESCRIZIONE_SINT` e `DESCRIZIONE` nello schema.

## Registrazione autorizzata

Usa una sessione dedicata con autocommit disattivato. Esegui i controlli e le scritture nella stessa transazione.

1. Rileggi i consuntivi dell'operatore per il mese e confronta i totali giornalieri con il prospetto. Se coincidono giorno, foglia e tipo, verifica anche durata e nota per distinguere un duplicato da un secondo intervento. Sospendi le voci in conflitto e ricalcola il saldo delle giornate coinvolte.
2. Esegui solo le `INSERT` autorizzate e ancora valide, compresa l'eventuale creazione della foglia richiesta. Mantieni intatti assenze, pianificazioni, stime e consuntivi preesistenti. Lascia liberi i minuti riservati all'utente.
3. Prima del `COMMIT` confronta il numero di righe, i minuti per giorno, il totale mensile e le foglie con il prospetto aggiornato. In caso di errore o differenze esegui `ROLLBACK` e indica le righe coinvolte.
4. Dopo il `COMMIT` rileggi le righe per verificare la persistenza. Se l'esito è incerto, verifica lo stato in una nuova sessione prima di qualsiasi nuovo tentativo.
