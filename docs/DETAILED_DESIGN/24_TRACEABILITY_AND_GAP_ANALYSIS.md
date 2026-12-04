# DD-24 — Tracciabilità requisiti e analisi degli scostamenti

Versione: 0.1  
Stato: prima revisione documentale sul repository; non è una certificazione  
Data revisione: 2026-12-04  
Riferimenti: `docs/REQUIREMENTS.md`, `docs/MASTER_DESIGN.md`, DD-01…DD-23.

## 1. Scopo e metodo

Questo documento collega i requisiti approvati alle specifiche e alle evidenze presenti nel repository. La revisione è stata condotta leggendo i documenti principali e i file applicativi elencati sotto. Non sostituisce esecuzione dei test, audit di sicurezza, verifica delle dipendenze, test di carico o collaudo con servizi esterni.

Regole di classificazione:
- **Presente**: esiste una struttura o un comportamento nel codice ispezionato.
- **Parziale**: esiste uno scaffold o una parte del flusso, ma mancano elementi richiesti.
- **Solo progettato**: requisito descritto nei documenti, senza implementazione verificata.
- **Da verificare**: servono test, ispezione ulteriore o evidenze runtime.
- **Bloccante produzione**: non deve essere considerato pronto per l'uso reale.

Non dedurre lo stato operativo dalla sola presenza di un file o di un endpoint.

## 2. Evidenze del repository ispezionate

- `backend/app/models.py`: modelli SQLAlchemy per utenti, bot, budget, finanza, approvazioni, audit, prenotazioni e avvisi.
- `backend/app/api.py`: autenticazione, bot, budget, richieste d'acquisto, funzioni finanziarie e avvisi.
- `backend/app/security.py`: hashing password e token JWT con scadenza e versione revocabile.
- `backend/app/finance.py`: calcolo gestionale del capitale e delle riserve.
- `backend/app/budget.py`: registrazione consumi e prenotazioni budget con idempotenza e lock PostgreSQL.
- `backend/app/ai_manager.py`: selezione profilo modello, filtro regione UE, prenotazione costo e chiamata a LiteLLM.
- `backend/app/tasks.py`: dieci task Celery che rifiutano esplicitamente la modalità reale e restituiscono solo esito scaffold.
- `backend/app/websocket.py`: stream eventi per utente autenticato, con verifica token/sessione.
- `backend/app/queues.py`: mappatura delle dieci code.
- `app/lib/`: client API, event stream, controller, login, dashboard e widget Liquid Glass.
- `backend/tests/`: test di fondazione, AI, code, WebSocket e Alertmanager.
- `backend/alembic/`: migrazioni database presenti; contenuto e copertura completa da verificare in una revisione dedicata.

## 3. Matrice requisiti → documenti → implementazione

| Area approvata | Specifiche | Evidenza codice osservata | Stato corrente | Blocco residuo |
|---|---|---|---|---|
| Flutter e backend FastAPI | DD-01, DD-04, DD-18 | App Flutter e API FastAPI presenti | Parziale | Completare schermate, flussi, gestione errori e test su dispositivi reali |
| PostgreSQL, Redis, Celery | DD-01, DD-03, DD-05 | Modelli SQLAlchemy, sessioni DB, Redis e task Celery presenti | Parziale | Verificare migrazioni, deployment, recovery, concorrenza e osservabilità |
| REST + WebSocket | DD-04 | API versionata e stream utente autenticato presenti | Parziale | Contratti completi, riconnessione client, versionamento, test carico e autorizzazioni per evento |
| Dieci bot indipendenti | DD-05, DD-09…DD-17 | Registro di dieci bot e dieci task/canali presenti | Parziale | I task sono scaffold di simulazione, non workflow di business |
| Sicurezza e sessioni | DD-02 | Password hash, JWT breve, token_version e owner dependency presenti | Parziale | MFA non verificata; matrice permessi, rate limit globale, CSRF/CORS, sessione dispositivo e threat model da collaudare |
| Audit non alterabile | DD-02, DD-03, DD-16 | Modello AuditEvent e modulo audit presenti; trigger/hash chain indicati nel progetto | Da verificare | Test di manomissione, concorrenza, restore, accesso DB privilegiato e retention |
| Budget AI €30/mese | DD-06 | Budget, usage, reservations, lock e test di limite presenti | Parziale | Verificare costi reali, riconciliazione timeout, reset periodo, race test e blocco configurazioni |
| Infrastruttura €20/mese separata | DD-19 | Categoria budget prevista | Solo progettato/parziale | Nessun provider/contratto/costo validato; telemetria fatture e hard cap operativo da completare |
| LiteLLM multi-modello | DD-06, DD-21 | AIManager e catalogo profili con regione UE presenti | Parziale | Configurazione provider, DPA/sub-responsabili, secret management e test end-to-end non dimostrati |
| Capitale iniziale €500 | DD-07 | FinanceSettings e seed/posizione iniziale presenti | Parziale | Riconciliazione con saldo reale, multi-valuta, lock e doppio conteggio da validare |
| Contabilità read-only | DD-07, DD-21 | Modelli e API per movimenti manuali/documenti presenti | Parziale | Open banking reale non implementato/verificato; import e classificazione documentale da costruire |
| Approvazione individuale acquisti | DD-08, DD-12 | Modello PurchaseApproval, schema e API richieste presenti | Parziale | Verificare end-to-end parametri congelati, scadenza, MFA, riserva atomica, replay e nessun side effect |
| Nessun ordine/pagamento automatico | DD-08, DD-14, DD-23 | I task rifiutano simulation=false e non eseguono azioni esterne | Presente nel perimetro scaffold ispezionato | Mantenere blocco anche nei futuri adapter e nei worker; test di sicurezza obbligatori |
| Cercatore/Controllore/Analista | DD-09…DD-11 | Specifiche dettagliate | Solo progettato | Fonti autorizzate, prove, scoring e workflow non implementati |
| Magazzino e Vendite | DD-13, DD-14 | Specifiche dettagliate; nessun adapter business verificato | Solo progettato | Ledger stock, prenotazioni, annunci, ordini e sincronizzazione da implementare |
| Fotografo | DD-15 | Specifica dettagliata | Solo progettato | Pipeline immagini, storage UE, controlli fedeltà e test non implementati |
| Segreteria | DD-16 | Specifica dettagliata | Solo progettato | Email, scansione, sandbox, quarantena e invio reale non implementati |
| Controllo Sistema | DD-17 | Alertmanager/Prometheus scaffolding e API avvisi presenti | Parziale | Runbook, recovery verificato, IDS, backup e alert end-to-end da completare |
| Dati e servizi UE | DD-19, DD-20, DD-21 | Policy documentata | Solo progettato | Residenza di ogni provider, supporto, log, sub-responsabili e backup da provare contrattualmente e tecnicamente |
| Backup e disaster recovery | DD-20 | Specifica presente | Solo progettato | Nessun backup remoto/restoration test dichiarato operativo |
| Simulazione 14 giorni | DD-23 | Task simulazione-only presenti | Parziale | Mancano orchestrazione, dataset, report automatico, controlli giornalieri e prove complete per tutti i flussi |
| Go-live e 60 giorni intensivi | DD-23 | Gate descritti | Solo progettato | Gate, telemetria, checklist e autorizzazione finale devono essere implementati |

## 4. Gap prioritari prima di qualsiasi uso reale

### P0 — Sicurezza e controllo degli effetti esterni
1. Rendere il blocco simulation-only non aggirabile: i worker e gli adapter devono verificare un kill switch server-side, ambiente, capability e autorizzazione; un parametro del task non deve poter abilitare da solo azioni reali.
2. Definire e testare MFA per approvazioni e operazioni sensibili.
3. Congelare l'approvazione su hash/versione di venditore, articolo, variante, quantità, prezzo massimo, spese, valuta, destinazione e scadenza.
4. Garantire atomicità tra verifica capitale, approvazione e riserva.
5. Definire autorizzazioni minime per Owner, servizi, bot e operatori tecnici; i bot non devono ereditare privilegi dell'Owner.
6. Verificare audit append-only contro manomissione e accesso amministrativo al database.

### P1 — Correttezza economica e operativa
1. Rivedere il calcolo del capitale libero contro il ledger: saldo iniziale, movimenti, spese previste e approvazioni non devono essere sottratti due volte.
2. Gestire in modo esplicito importi e valute; fino a supporto FX, bloccare o isolare valute diverse da EUR.
3. Definire stati e riconciliazione degli esiti incerti di ordini, pagamenti, email e prenotazioni.
4. Aggiungere test concorrenti per budget AI, capitale e riserve.
5. Definire le soglie di freschezza dei dati finanziari e delle offerte.

### P2 — Operatività e disponibilità
1. Implementare adapter esterni soltanto dopo verifica delle API e dei termini delle piattaforme.
2. Configurare backup indipendente in UE e test di restore con misurazione RPO/RTO.
3. Implementare osservabilità completa, alert, runbook, rollback e incident response.
4. Completare app Flutter e test su iOS/Android; la presenza del codice Flutter non significa che l'app sia installabile.
5. Eseguire simulazione end-to-end di almeno 14 giorni e documentarne i risultati.

## 5. Sequenza raccomandata di completamento

1. **Contratti e invarianti**: definire stati, transizioni, permessi, idempotenza, errori e versionamento comuni.
2. **Fondazione backend**: migrazioni, sicurezza, audit, kill switch, capitale e budget con test di concorrenza.
3. **API/app**: contratti REST/WebSocket e interfaccia completa con stati offline, stale e approvazioni.
4. **Workflow interni**: opportunità, controlli, analisi, acquisti simulati, magazzino e vendite senza provider reali.
5. **Adapter sandbox**: contratti e test con mock, senza credenziali reali.
6. **Infrastruttura UE**: provider, DPA, segreti, storage, backup, monitoring e restore.
7. **Simulazione integrata**: 14 giorni minimi, report e risoluzione anomalie.
8. **Autorizzazione finale**: solo dopo gate documentati e approvazione esplicita dell'Owner.

## 6. Criterio di completamento

Un requisito può passare a **Progettato** solo quando il capitolo contiene flussi, stati, permessi, casi limite, errori, sicurezza, audit e test. Passa a **Implementato** solo con codice e test pertinenti superati. Passa a **Operativo** solo con configurazione, evidenza runtime e collaudo nell'ambiente previsto.

Nessun capitolo o bot può essere dichiarato operativo sulla base della sola documentazione.


## 7. Estensione della revisione DD-28…DD-34

La revisione successiva ha approfondito i seguenti aspetti:
- **DD-28:** mappa delle route realmente osservate in `backend/app/api.py`, dei modelli ORM esistenti e dei gap tra API proposte e implementazione.
- **DD-29:** contratti operativi, input/output, limiti e test per tutti i dieci bot.
- **DD-30:** specifica delle schermate Flutter, stati stale/offline/error, flussi di approvazione e test UI.
- **DD-31:** threat model, confini di fiducia, prompt injection, supply chain, rischi e condizioni di blocco produzione.
- **DD-32:** runbook di pausa, budget, infrastruttura, backup, database, provider, dipendenze e rilascio.
- **DD-33:** envelope eventi, comandi, dati monetari, prove, approvazioni, errori e versionamento.
- **DD-34:** backlog P0-P3 e gate G0-G6 con Definition of Done verificabile.

Questi documenti aumentano la precisione della progettazione ma non modificano da soli il codice e non chiudono i gap. La matrice delle sezioni 3 e 4 rimane la fotografia della prima revisione; ogni requisito deve essere riclassificato soltanto dopo commit applicativo, test e prova CI.

## 8. Priorità aggiornata

1. **P0:** approvazioni acquisto con hash/versione/MFA, riserva capitale atomica, kill switch verificato dai worker, audit/idempotenza.
2. **P1:** outbox/inbox, modelli opportunità/prove/analisi, prodotti e stock ledger, lifecycle task e contratti eventi.
3. **P2:** workflow simulati per dieci bot e completamento Flutter.
4. **P3:** provider, adapter, backup indipendente, monitoring e servizi esterni.

Non abilitare ordini, pagamenti, pubblicazioni o invii reali come scorciatoia per colmare i gap.
