---
name: inserisci-attivita
description: Ricostruisci i consuntivi mensili di un operatore in Magia confrontando ticket e registrazioni Oracle con email Outlook e note di lavoro. Usa per verificare ore, foglie e riunioni, preparare prospetti o INSERT e registrare le sole attività autorizzate.
---

# Inserisci attività

## Definisci il perimetro

Ricava dalla richiesta e dal profilo di lavoro disponibile l'operatore ERP, il mese e l'anno. Verifica società e divisione prima di interrogare i dati dell'operatore. Chiedi insieme i soli dati mancanti o ambigui. Considera il periodo dal primo giorno del mese incluso al primo del mese successivo escluso.

Una richiesta di prospetto o di SQL autorizza la sola lettura. La conferma di date e durate serve a ricostruire il lavoro. Per scrivere occorre una richiesta esplicita riferita all'operatore, al periodo e alle voci concordate. Crea una nuova foglia solo se richiesta per un intervento specifico.

## Ricostruisci le attività

1. **Consuntivi e ticket.** Segui le [regole Oracle](references/oracle.md) per leggere le registrazioni esistenti e risalire dal ticket alla foglia di lavoro. Verifica cliente, oggetto e progetto, soprattutto quando più ticket hanno titoli simili.
2. **Outlook.** Usa il connettore Outlook Email per cercare nella posta inviata, nella posta in arrivo e nelle conversazioni di assistenza pertinenti al periodo. Privilegia le risposte che documentano un intervento. Se manca il connettore, prosegui con le altre fonti senza accedere al desktop.
3. **Note di lavoro.** Se l'utente usa Obsidian, cerca nel vault di lavoro indicato o già configurato. Chiedi il percorso se serve. Segui la struttura delle cartelle e le date delle note, limitando la ricerca ai contenuti lavorativi pertinenti al mese.
4. **Riunioni e riscontri.** Incrocia giorno, progetto, note ed eventuali consuntivi accessibili del collega indicato. Un invito o una sigla nelle note non bastano a confermare la partecipazione. Riunisci le fonti che descrivono lo stesso intervento per evitare doppi conteggi.

Segnala le fonti mancanti e prosegui con quelle disponibili. Se Oracle non è accessibile, distingui le attività ricostruite dalle registrazioni da verificare. Lascia sconosciuti i totali già registrati e il saldo.

## Conferma e calcola il saldo

Presenta un elenco numerato con attività, data, foglia, minuti già registrati e minuti da aggiungere. Chiedi conferma solo dei punti aperti, inclusi partecipazione, giorno effettivo e durata. Se conosci solo la data dell'email, proponila come provvisoria. Per una foglia ambigua chiedi il numero DPM o lascia la voce in sospeso.

Verifica calendario, festività e orario dell'operatore per ciascun giorno. Se manca l'orario, chiedilo prima di calcolare le ore mancanti. Tieni separati lavoro e assenze. Calcola in minuti, contando ogni voce una volta.

**Minuti da coprire** = minuti previsti − lavoro già registrato − assenze già registrate − nuove attività confermate − minuti ancora riservati all'inserimento manuale.

Compila il residuo con un'attività di progetto solo se l'utente lo chiede e la foglia è verificata. Ricalcola il residuo quando cambia un intervento o una riunione. Se il saldo è negativo, segnala l'eccedenza e sospendi le voci in conflitto. Preserva le registrazioni esistenti.

## Consegna

- **Prospetto.** Mostra in chat una tabella giornaliera con attività, foglia, tipo, durata, ore già registrate, assenze, nuove ore, quote manuali e saldo. Distingui le date proposte e le voci in sospeso dai totali confermati.
- **Bozza SQL.** Prepara in chat le `INSERT` per le voci verificate seguendo le [regole Oracle](references/oracle.md). Indica quali dati mancano per le altre.
- **Registrazione autorizzata.** Applica i [controlli di transazione](references/oracle.md#registrazione-autorizzata). Riporta l'esito, le righe inserite, il totale mensile verificato, le eventuali foglie create e le voci rimaste in sospeso o affidate all'utente.
