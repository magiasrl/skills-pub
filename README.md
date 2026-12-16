# Skill per Magia

## [Inserisci attività](inserisci-attivita/SKILL.md)

Ricostruisce i consuntivi mensili di un operatore a partire da ticket e registrazioni Oracle, email di Outlook e note di lavoro. Prepara un prospetto o una bozza SQL. Scrive nel database solo su richiesta esplicita e per le voci concordate.

Per usarla in Codex, copia la cartella [`inserisci-attivita`](inserisci-attivita/), incluse le sottocartelle, in `$CODEX_HOME/skills/` (di norma `~/.codex/skills/`). Se hai già una versione personalizzata, confrontale prima di sostituirla.

> $inserisci-attivita Prepara il prospetto del mese scorso. Confronta i ticket con la posta inviata e indica i giorni con ore mancanti. Non registrare nulla.

La skill usa gli accessi già configurati nell'ambiente di lavoro. Il [riferimento Oracle](inserisci-attivita/references/oracle.md) descrive i controlli per il proprio ambiente. Le note Obsidian sono facoltative.
