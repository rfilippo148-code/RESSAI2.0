# Sviluppo locale

Requisiti: Python 3.12+, Docker Compose e Flutter stable.

## Avvio backend e worker in ambiente locale

1. Copiare `.env.example` in `.env`. Impostare `APP_SECRET_KEY` con un valore casuale di almeno 32 caratteri e sostituire le password locali di PostgreSQL e Redis. I valori di esempio sono esclusivamente per test locali.
2. Avviare database, Redis e API:
   ```bash
   docker compose -f docker-compose.yml -f docker-compose.app.yml --profile application up -d db redis api
   ```
3. Applicare le migrazioni:
   ```bash
   docker compose -f docker-compose.yml -f docker-compose.app.yml run --rm api alembic upgrade head
   ```
4. Creare il primo proprietario: impostare `BOOTSTRAP_OWNER_EMAIL` e `BOOTSTRAP_OWNER_PASSWORD` nel file `.env`, quindi eseguire:
   ```bash
   docker compose -f docker-compose.yml -f docker-compose.app.yml run --rm api python -m app.cli
   ```
   Usare una password casuale, lunga e non riutilizzata. Non inviare credenziali in chat e non inserirle nel repository.
5. Avviare i dieci worker isolati:
   ```bash
   docker compose -f docker-compose.yml -f docker-compose.app.yml --profile application --profile workers up -d
   ```
6. API locale: `http://127.0.0.1:8000`. La documentazione API è disponibile soltanto fuori dalla modalità production.

## Flutter

Da `app/` eseguire `flutter pub get`, poi `flutter analyze` e `flutter test`.

## Test backend

Da `backend/`:
```bash
pip install -r requirements.txt
pytest -q
ruff check --select F app tests
```

## Limiti attuali

I dieci worker e le code indipendenti sono predisposti, ma i task sono ancora scaffolding di simulazione: non eseguono flussi aziendali reali. L'API ha un primo login email/password, consultazione protetta di bot e budget, endpoint di capitale commerciale, richieste di approvazione acquisto circoscritte, con scadenza, idempotenza, audit e blocco se il capitale libero non basta. Il ledger considera soltanto movimenti aziendali verificati; il collegamento bancario in sola lettura e l'importazione documentale devono ancora essere integrati. L'approvazione registra il consenso ma non invia ordini né pagamenti.

Non sono ancora implementati MFA, rate limiting, revoca sessioni, WebSocket applicativo autenticato, orchestrazione completa dei bot, provider AI, connettori marketplace/banca/email/spedizioni/pagamenti, backup cloud automatizzati, deploy UE e collaudo di ripristino. Non esporre l'API pubblicamente e non usare dati reali finché hardening, integrazioni, verifiche legali e test end-to-end non saranno completati.

Il file `docker-compose.app.yml` è una configurazione di sviluppo e non un deployment di produzione: in produzione servono secret manager, TLS, policy di rete, backup esterni cifrati, monitoraggio, gestione degli accessi e verifica della residenza UE per ogni fornitore e subfornitore.


## Budget mensile e contabilità: API aggiunte

- I movimenti importati entrano sempre non verificati e non aziendali. Solo il proprietario può verificarli e dichiarare se appartengono all'attività; i movimenti personali restano esclusi dai calcoli.
- Riserve fiscali, sicurezza e crescita sono gestibili separatamente. Le spese previste sono registrate e sottratte dal capitale libero.
- Il registro consumi mensile distingue budget AI condiviso e infrastruttura. La funzione `record_budget_usage` applica un limite rigido, serializza gli aggiornamenti concorrenti e rifiuta i consumi oltre soglia; le chiavi idempotenti impediscono doppie registrazioni.
- Il budget AI può essere analizzato per bot. Non è ancora collegato a un provider AI, quindi nessun consumo API viene generato automaticamente.
- Gli acquisti sono espressi in EUR finché non sarà realizzato e testato un modulo di conversione valutaria. Le richieste approvate riservano capitale ma non eseguono ordini o pagamenti.


L'app Flutter usa REST per login, dashboard, budget, capitale e richieste di acquisto. Il canale WebSocket autenticato riceve eventi utente e aggiorna la dashboard; invia heartbeat periodici e tenta la riconnessione con backoff. Il backend ricontrolla scadenza e revoca della sessione sugli heartbeat e almeno ogni 45 secondi.


## Prenotazione preventiva del budget

Prima di una chiamata AI o di un servizio tecnico a pagamento, il futuro gateway deve prenotare il costo massimo stimato con `reserve_budget`. Le prenotazioni attive riducono immediatamente il residuo disponibile e impediscono che dieci bot consumino contemporaneamente lo stesso margine. Al termine, `settle_budget_reservation` sostituisce la stima con il costo effettivo; se la spesa supera la stima, l'evento viene registrato come `overrun` e ulteriori prenotazioni vengono bloccate dal limite. Le operazioni fallite rilasciano la prenotazione. Il gateway/provider AI non è ancora collegato: il meccanismo è predisposto e testato, ma non genera chiamate o costi.
