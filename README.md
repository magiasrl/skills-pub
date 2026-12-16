# Skill per Magia

## [Inserisci attività](inserisci-attivita/SKILL.md)

Ricostruisce i consuntivi mensili dai ticket e dalle registrazioni Oracle. Può confrontarli con la posta Outlook, il calendario Microsoft e le note di lavoro in Obsidian. Prepara un prospetto o una bozza SQL. Scrive nel database solo su richiesta esplicita e per le voci concordate.

### Primo utilizzo

1. Copia [`inserisci-attivita`](inserisci-attivita/) con le sottocartelle in `$CODEX_HOME/skills/` (di norma `~/.codex/skills/`). Servono Oracle SQLcl e Python 3.9 o successivo con i fusi orari IANA, come quello incluso in Codex. Se hai personalizzato la versione precedente, conservala in una cartella privata prima di aggiornarla.
2. In una nuova chat di Codex scrivi **Configura Inserisci attività**. La skill ti guida nella scelta del database, dell'operatore a cui attribuire le ore e dell'orario di lavoro. Inserisci l'eventuale password solo nel terminale di SQLcl.
3. Scegli le fonti da collegare, i colleghi da cui riprendere le riunioni e come trattare le ore rimaste libere. Puoi lasciarle scoperte o distribuirle fra le attività principali. Se ti interrompi, la skill riprende dalle risposte salvate.
4. Quando compare la conferma, digita `/` in chat e scegli **Inserisci attività**. Scrivi per esempio “Prepara il prospetto del mese scorso e indica i giorni con ore mancanti”.

### Utilizzi successivi

Richiama la skill e indica il periodo. Per cambiare una scelta basta dire, per esempio, “Aggiorna il mio profilo e disattiva il calendario”. Se il profilo manca, la [configurazione guidata](inserisci-attivita/references/configurazione.md) parte automaticamente e si conclude prima di elaborare qualsiasi mese.

Il file personale è in `%LOCALAPPDATA%\Magia\inserisci-attivita\config.json` su Windows oppure `~/.config/Magia/inserisci-attivita/config.json` sugli altri sistemi. Contiene preferenze, identificativi e il nome della connessione. SQLcl conserva la password e i plugin Microsoft gestiscono l'accesso a Outlook. Tieni il file fuori da Git e non condividerlo.
