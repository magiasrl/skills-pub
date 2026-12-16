# Configurazione guidata

Guida l'utente in chat, in italiano semplice, un gruppo breve alla volta. Spiega che salverai sul dispositivo le scelte per i mesi successivi. Fai tu le verifiche e compila il profilo. All'utente lascia le decisioni e l'accesso personale a SQLcl e Microsoft. Evita di chiedergli file, JSON o comandi che puoi eseguire tu.

Salva le risposte già date nella richiesta e ogni gruppo appena disponibile. Se l'utente ha detto sì per una fonte, per le riunioni o per la copertura dei residui ma mancano dettagli, salva subito `true` per quella scelta, per esempio `{"calendario":true}`. Sostituiscilo con il valore definitivo appena verificato. Una scelta negativa è definitiva fino a una richiesta di modifica. Non dedurre un “no” dal silenzio.

Se `stato` è `incompleto`, chiedi solo i dati `mancanti`. Per le voci `in_attesa` completa il collegamento o chiedi i dettagli senza ripetere la domanda iniziale. Se è `da_verificare`, passa ai controlli prima dell'attivazione.

Durante la configurazione limita le letture ai controlli degli accessi e alle anagrafiche necessarie. Non ricostruire il mese, leggere messaggi o note, preparare INSERT o scrivere nel gestionale.

## Oracle e operatore

1. «A quale database Magia ti colleghi? Hai già una connessione salvata in SQLcl? Per chi vanno registrate le ore?» Cerca `sql` nel PATH e verifica che sia Oracle SQLcl. Se necessario aiuta a individuare l'installazione e a renderla disponibile. Accetta il nome della connessione oppure aiuta a identificarla tra gli alias locali con `CONNMGR LIST`, senza pubblicare l'elenco.
2. Se serve crearla, raccogli utente Oracle, alias TNS oppure server, porta e nome servizio. Proponi un nome semplice e libero per la connessione. Prepara il comando con i dati indicati. Fai inserire la password **solo al prompt privato di SQLcl**, in un terminale locale controllato dall'utente, mai in chat, argomenti, script o file del profilo. Spiega che `-savepwd` affida il salvataggio a SQLcl. Una connessione esistente funzionante va riutilizzata. Non sovrascriverne altre.

   ```text
   sql /nolog
   CONNECT -savepwd -save <nome> <utente>@//<server>:<porta>/<servizio>
   EXIT ROLLBACK
   ```

   Per TNS usa `<utente>@<alias_TNS>`. Se necessario consulta la [guida di Oracle alle connessioni](https://docs.oracle.com/en/database/oracle/sql-developer-command-line/25.4/sqcug/connecting-database.html). Non esportare il deposito credenziali.
3. Verifica tu che la connessione salvata funzioni in una nuova sessione `sql /nolog`. Se chiede ancora una password o fallisce il login, interrompi il tentativo e risolvi solo quel passaggio con l'utente.

   ```sql
   CONNECT -name <nome>
   SET TRANSACTION READ ONLY;
   SELECT USER, SYS_CONTEXT('USERENV','SERVICE_NAME') FROM dual;
   EXIT ROLLBACK
   ```

   Confronta con il database concordato e registra `connessione`, `utente_db` e `servizio`. Tieni host e parametri di rete nella connessione SQLcl.
4. Verifica `schema`, `societa`, `divisione` e `operatore` di destinazione. Se l'utente conosce solo il nome, cerca una corrispondenza nell'anagrafica accessibile e proponi le opzioni pertinenti. Chiarisci le ambiguità mostrando nomi comprensibili. L'utente del database può essere diverso dall'operatore.

## Fonti facoltative

Chiedi separatamente «Vuoi usare le email di lavoro con il plugin Outlook via MCP?», «Vuoi includere anche il calendario Microsoft?» e «Usi Obsidian per le note di lavoro?». Permetti qualunque combinazione, anche nessuna.

- **Posta e calendario**. Per ciascun sì verifica gli strumenti MCP effettivamente disponibili di Outlook Email e Outlook Calendar. Se mancano, usa la gestione plugin disponibile in Codex per cercare e proporre il connettore richiesto. In alternativa guida l'utente a cercarlo nella sezione dei plugin e a collegare l'account di lavoro. Login e consenso avvengono nell'interfaccia Microsoft. Non chiedere password, token o codici in chat. Ricontrolla la disponibilità e verifica in lettura il profilo della casella o l'elenco calendari, senza aprire contenuti. Se c'è più di una scelta chiedi quale usare. Salva in `posta` e `calendario` il rispettivo identificativo o nome univoco. Un'opzione disabilitata vale `null`. Un plugin collegato per la posta non dimostra l'accesso al calendario.
- **Obsidian**. Se sì, chiedi la cartella delle note lavorative, anche interna al vault. Verifica che sia una directory leggibile e registra il percorso assoluto in `obsidian`. Se no salva `null`.
- Se un collegamento scelto manca o richiede un nuovo accesso, conserva i progressi. Offri di completare il collegamento o escludere esplicitamente quella fonte. Non attivare il profilo con verifiche pendenti.

## Orario, riunioni e ore senza riscontri

- «Quali giorni lavori e quante ore fai in ciascuno? Quale calendario festivo e fuso orario segui?» Proponi i dati già disponibili e verifica le eccezioni ricorrenti. Salva `minuti_settimana` come sette interi da lunedì a domenica, `festivita` come calendario di riferimento e `fuso` come zona IANA.
- «Da quali colleghi vuoi riprendere le riunioni come proposte? Puoi anche scegliere nessuno.» Risolvi i nomi in codici operatore verificati per il perimetro scelto. Salva `colleghi_riunioni` come elenco senza duplicati oppure `[]`.
- «Se restano ore senza riscontri, preferisci lasciarle libere o proporle sulle tue attività principali?» Per ore libere salva `attivita_residue` come `[]`. Altrimenti chiedi i progetti in linguaggio comune. Cerca e verifica le [foglie e i tipi](oracle.md#ticket-e-foglie) con l'utente. Con una sola attività usa il 100%, con più attività concorda percentuali intere per un totale del 100%. Salva le voci nell'ordine scelto. La preferenza riguarda il prospetto. Ogni registrazione richiede ancora un'autorizzazione specifica.

## Salvataggio e attivazione

Esegui `scripts/profilo.py` con Python 3 dalla cartella della skill. `salva` riceve da standard input un oggetto JSON UTF-8 con i soli campi raccolti, li unisce agli altri e restituisce lo stato. Conserva codici e ID come stringhe. Per esempio in PowerShell, dopo una risposta negativa sulle note, esegui `'{"obsidian":null}' | python scripts/profilo.py salva`. Non creare file intermedi nel progetto.

Questo esempio illustra il formato dell'input. Non usare i valori come impostazioni predefinite.

```json
{
  "connessione": "esempio",
  "utente_db": "DEMO",
  "servizio": "TEST",
  "schema": "DEMO",
  "societa": "1",
  "divisione": "1",
  "operatore": "OP01",
  "minuti_settimana": [480, 480, 480, 480, 360, 0, 0],
  "festivita": "Italia, Milano",
  "fuso": "Europe/Rome",
  "posta": "lavoro@example.invalid",
  "calendario": "Lavoro",
  "obsidian": null,
  "colleghi_riunioni": ["OP02"],
  "attivita_residue": [{"foglia": "123", "tipo": "32", "percentuale": 100}]
}
```

Il file è `%LOCALAPPDATA%\Magia\inserisci-attivita\config.json` su Windows e `~/.config/Magia/inserisci-attivita/config.json` sugli altri sistemi. Usa il profilo personale fuori da Git. Se la sandbox limita la scrittura, richiedi l'accesso al solo profilo. Non ripiegare sulla cartella della skill.

1. Quando `mancanti` e `in_attesa` sono vuoti, controlla connessione, perimetro e tutte le fonti selezionate. Per una modifica esplicita usa `salva` solo sui campi interessati e verifica le dipendenze che cambiano, incluse foglie e colleghi se cambia l'operatore.
2. Solo dopo esito positivo esegui `python scripts/profilo.py attiva`, poi `python scripts/profilo.py stato`. Il programma verifica il formato e la cartella delle note. Spetta a te verificare gli accessi reali.
3. Solo se lo stato riletto è `pronto`, riepiloga operatore, orario, fonti e regole per riunioni e residui. Concludi con «Configurazione salvata. Digita `/` in chat, scegli **Inserisci attività** e scrivi, per esempio, “Prepara il prospetto del mese scorso”.» Fermati e attendi una nuova richiesta. Non riutilizzare eventuali autorizzazioni della configurazione.

## Recupero

- Se mancano Python o i permessi, individua Python 3.9 o successivo con i fusi IANA (su Windows cerca l'interprete di Codex con `tzdata`) o risolvi l'accesso al profilo, poi riprova `stato` prima di chiedere dati.
- Se un campo è mancante o invalido, correggi solo quello con `salva`. Per file illeggibile o di versione sconosciuta preserva l'originale senza stamparlo. Proponi di recuperarlo o, su richiesta, di rinominarlo accanto al profilo con suffisso univoco e ripartire.
- Se un accesso scade dopo l'attivazione, ripristina solo la connessione interessata. Una disconnessione temporanea non cancella le preferenze.
