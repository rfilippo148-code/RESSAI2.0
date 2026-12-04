# Sviluppo locale

Requisiti: Python 3.12+, Docker Compose e Flutter stable.

## Avvio backend e worker in ambiente locale

1. Copiare `.env.example` in `.env`. Impostare `APP_SECRET_KEY` con un valore casuale di almeno 32 caratteri, sostituire le password locali di PostgreSQL e Redis e generare `LITELLM_MASTER_KEY` e `LITELLM_SALT_KEY` casuali. Il salt LiteLLM deve essere conservato stabilmente e non cambiato dopo aver salvato credenziali provider. I valori di esempio sono esclusivamente per test locali.
2. Avviare database, Redis, API e gateway LiteLLM:
   ```bash
   docker compose -f docker-compose.yml -f docker-compose.app.yml -f docker-compose.monitoring.yml --profile application --profile monitoring up -d db redis api litellm prometheus alertmanager grafana loki alloy postgres-exporter-ressai postgres-exporter-litellm redis-exporter node-exporter
   ```
   LiteLLM usa un database PostgreSQL separato chiamato `litellm`; lo script di inizializzazione lo crea quando il volume PostgreSQL è nuovo. Se il volume esiste già, creare una volta il database `litellm` manualmente prima di avviare il gateway.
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
6. API locale: `http://127.0.0.1:8000`. LiteLLM Admin UI locale: `http://127.0.0.1:4000/ui`; non esporre questa porta pubblicamente. Usa la master key soltanto per amministrare il gateway. Aggiungi i provider e i modelli dopo aver scelto credenziali e regioni conformi UE; crea quindi una virtual key dedicata all'app e inseriscila in `LITELLM_API_KEY`. La configurazione iniziale non contiene modelli, quindi nessuna chiamata AI può partire finché il catalogo non è configurato. La documentazione API FastAPI è disponibile soltanto fuori dalla modalità production.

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

Non sono ancora implementati MFA/passkey tramite provider specializzato, orchestrazione completa dei bot, fallback automatici tra provider LiteLLM configurati, connettori marketplace/banca/email/spedizioni/pagamenti, Infisical, backup cloud automatizzati, deploy UE e collaudo di ripristino. Lo stack Grafana/Prometheus/Loki e le metriche operative sono ora presenti come overlay di sviluppo. Rate limiting login, revoca sessioni e WebSocket autenticato sono invece già presenti. Non esporre l'API pubblicamente e non usare dati reali finché hardening, integrazioni, verifiche legali e test end-to-end non saranno completati.

Il file `docker-compose.app.yml` è una configurazione di sviluppo e non un deployment di produzione: in produzione servono secret manager, TLS, policy di rete, backup esterni cifrati, monitoraggio, gestione degli accessi e verifica della residenza UE per ogni fornitore e subfornitore.


## Budget mensile e contabilità: API aggiunte

- I movimenti importati entrano sempre non verificati e non aziendali. Solo il proprietario può verificarli e dichiarare se appartengono all'attività; i movimenti personali restano esclusi dai calcoli.
- Riserve fiscali, sicurezza e crescita sono gestibili separatamente. Le spese previste sono registrate e sottratte dal capitale libero.
- Il registro consumi mensile distingue budget AI condiviso e infrastruttura. La funzione `record_budget_usage` applica un limite rigido, serializza gli aggiornamenti concorrenti e rifiuta i consumi oltre soglia; le chiavi idempotenti impediscono doppie registrazioni.
- Il budget AI può essere analizzato per bot. LiteLLM è predisposto come gateway centrale; il catalogo provider/modelli è volutamente vuoto finché non vengono selezionati provider, modelli e regioni UE.
- Gli acquisti sono espressi in EUR finché non sarà realizzato e testato un modulo di conversione valutaria. Le richieste approvate riservano capitale ma non eseguono ordini o pagamenti.


L'app Flutter usa REST per login, dashboard, budget, capitale e richieste di acquisto. Il canale WebSocket autenticato riceve eventi utente e aggiorna la dashboard; invia heartbeat periodici e tenta la riconnessione con backoff. Il backend ricontrolla scadenza e revoca della sessione sugli heartbeat e almeno ogni 45 secondi.


## Prenotazione preventiva del budget

Prima di una chiamata AI o di un servizio tecnico a pagamento, il futuro gateway deve prenotare il costo massimo stimato con `reserve_budget`. Le prenotazioni attive riducono immediatamente il residuo disponibile e impediscono che dieci bot consumino contemporaneamente lo stesso margine. Al termine, `settle_budget_reservation` sostituisce la stima con il costo effettivo; se la spesa supera la stima, l'evento viene registrato come `overrun` e ulteriori prenotazioni vengono bloccate dal limite. Le operazioni fallite rilasciano la prenotazione. LiteLLM è predisposto come gateway ma non contiene ancora provider/modelli né credenziali di inferenza: il meccanismo di prenotazione è testato, ma nessuna chiamata o costo AI viene generato finché non si configura il catalogo.


Per attivare il monitoraggio locale su host Linux, avviare anche `docker-compose.monitoring.yml` con i profili `application` e `monitoring`. Grafana è disponibile soltanto su `http://127.0.0.1:3000`; Prometheus su `http://127.0.0.1:9090`. Alloy legge i log Docker da `/var/lib/docker/containers`, quindi questo overlay è predisposto per host Linux; Docker Desktop può richiedere un percorso log specifico.


## Alertmanager e notifiche di sistema

Prima di avviare il profilo monitoring, crea un token casuale condiviso tra Alertmanager e API. Dalla cartella principale del repository esegui: mkdir -p .secrets; openssl rand -hex 32 > .secrets/alertmanager_webhook_token; chmod 600 .secrets/alertmanager_webhook_token. Il file è escluso da Git e viene montato come secret Docker; non copiarlo in chat e non inserirlo nel repository. La variabile ALERTMANAGER_WEBHOOK_SECRET_FILE nel file .env deve indicare il percorso locale del file. Il compose monta il secret nell'API e in Alertmanager. Prometheus carica le regole per indisponibilità API/exporter, spazio disco, arretrato code, errori HTTP 5xx e latenza; Alertmanager inoltra gli stati firing e resolved all'endpoint autenticato RESSAI. L'interfaccia Alertmanager è raggiungibile solo in locale su http://127.0.0.1:9093.


## Controllo bot e avvisi nell'app

Il proprietario può abilitare o disabilitare singolarmente i bot con `PUT /api/v1/bots/{bot_code}/enabled`. La modifica è registrata nell'audit e notificata in tempo reale; abilita soltanto il bot nel registro, non avvia task aziendali né autorizza azioni esterne. I task Celery restano simulazioni di scaffolding fino all'implementazione dei workflow. La schermata Operazioni dell'app legge gli avvisi di sistema da `GET /api/v1/system/alerts` e permette di prendere in carico gli avvisi attivi con `POST /api/v1/system/alerts/{alert_id}/acknowledge`.
