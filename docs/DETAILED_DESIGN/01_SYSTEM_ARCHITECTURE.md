# DD-01 — Architettura dettagliata di sistema RESSAI

Versione: 0.1
Stato: prima specifica dettagliata da revisionare
Riferimenti: docs/REQUIREMENTS.md, docs/MASTER_DESIGN.md, docs/ARCHITECTURE.md.

## 1. Scopo e perimetro
Definire componenti, responsabilità e confini di RESSAI: app Flutter, API centrale, database, broker, dieci worker, gateway AI, adapter esterni, storage, sicurezza e osservabilità.

Questa specifica non seleziona ancora provider cloud, autenticazione, AI, banca, email o marketplace. Non autorizza acquisti di server o servizi. Le scelte dei fornitori saranno documentate separatamente con costi, residenza UE, DPA, sub-responsabili, accessi e modalità di uscita.

## 2. Principi architetturali inderogabili

| ID | Principio | Conseguenza |
|---|---|---|
| ARC-001 | PostgreSQL è la fonte autorevole | Stati e decisioni finali persistono nel DB; cache e broker non sono autorità |
| ARC-002 | Il backend decide | Client e worker non possono attribuirsi permessi |
| ARC-003 | Fail closed | Dati, identità, policy o approvazioni mancanti bloccano l'azione |
| ARC-004 | Responsabilità separate | API, orchestratore, worker e adapter hanno responsabilità e credenziali distinte |
| ARC-005 | Effetti esterni protetti | Nessun ordine, pagamento o comunicazione sensibile senza policy e approvazione previste |
| ARC-006 | Idempotenza end-to-end | Retry, webhook e comandi ripetuti non duplicano effetti |
| ARC-007 | Tracciabilità | Correlation ID, actor, policy, esito e motivazione sono registrati |
| ARC-008 | Residenza UE | Dati e telemetria rispettano i vincoli UE e contrattuali approvati |
| ARC-009 | Budget rigidi | Ogni costo tecnico è verificato e prenotato prima dell'esecuzione |
| ARC-010 | Recuperabilità | Errori e interruzioni producono stati riconciliabili, mai successi presunti |
| ARC-011 | Simulazione isolata | In simulazione gli adapter con effetti reali sono tecnicamente non invocabili |
| ARC-012 | API ufficiali | Vietato aggirare protezioni o termini delle piattaforme |

## 3. Vista logica dei componenti

```text
OWNER
  |
App Flutter — REST / WebSocket autenticato
  |
API FastAPI
  |-- Autenticazione, sessioni e autorizzazioni
  |-- Policy engine e servizi di dominio
  |-- Audit, idempotenza e outbox transazionale
  |-- API dashboard, finanza, prodotti, acquisti e operazioni
  |
PostgreSQL — fonte di verità
  |
Outbox dispatcher / scheduler
  |
Redis + Celery
  |
Dieci worker isolati:
Vendite | Magazzino | Contabilità | Gestore Acquisti | Cercatore
Controllore | Analista | Fotografo | Segreteria | Controllo Sistema
  |
Servizi di dominio condivisi
  |-- LiteLLM -> provider AI autorizzati
  |-- Adapter marketplace / banca / email / corrieri
  |-- Object storage UE per foto, documenti e allegati

Osservabilità: Prometheus, Alertmanager, Grafana, Loki
Segreti: Infisical
Backup: copie cifrate e indipendenti in UE
```

Il diagramma descrive confini logici, non impone un microservizio o server distinto per ogni blocco. La distribuzione fisica sarà definita nella specifica infrastrutturale e dovrà rispettare il tetto di spesa.

## 4. Componenti e responsabilità

### 4.1 App Flutter
Responsabilità:
- autenticare l'utente tramite il flusso identità approvato;
- mostrare dati backend con fonte e timestamp;
- raccogliere comandi e conferme esplicite;
- visualizzare modalità, bot, connettori, budget, capitale, avvisi e attività;
- inviare richieste REST e ricevere eventi WebSocket autenticati.

Divieti:
- non calcola il capitale autorizzabile;
- non decide permessi o stati finali;
- non conserva segreti provider;
- non dichiara riuscita un'azione prima della conferma backend;
- non esegue operazioni sensibili offline.

### 4.2 API FastAPI
Responsabilità:
- autenticazione, sessioni e autorizzazione;
- validazione input, rate limit e versionamento contratti;
- policy engine per operazioni e stati;
- servizi di dominio e transazioni PostgreSQL;
- audit e idempotenza;
- outbox ed eventi realtime;
- richieste, approvazioni, budget, capitale, inventario e configurazioni;
- health, readiness e metriche interne.

Le route HTTP devono restare sottili: validano, autorizzano e invocano servizi di dominio. La logica aziendale non deve essere duplicata tra route e worker.

### 4.3 PostgreSQL
È l'autorità per identità applicative, sessioni, configurazioni, stato bot, task persistenti, prodotti, opportunità, inventario, richieste, approvazioni, riserve, movimenti, budget, costi, comunicazioni, quarantena, audit, incidenti, alert e outbox.

Modifiche correlate a capitale, riserve, approvazioni e giacenze devono essere transazionali e protette da vincoli/lock adeguati. Redis non sostituisce i vincoli del database.

### 4.4 Redis e Celery
Redis serve per broker, cache, rate limit, lock brevi e pub/sub. Non conserva l'unica copia di uno stato aziendale.

Celery distribuisce task a code isolate. Ogni worker:
- usa identità tecnica dedicata;
- legge solo le code assegnate;
- rilegge dal DB i dati necessari;
- ricontrolla pausa globale, pausa bot, ambiente e policy all'esecuzione;
- registra heartbeat, inizio, fine, errore e tentativi;
- applica timeout e retry limitati;
- invia in dead-letter i task non recuperabili;
- non conserva in memoria stato aziendale critico.

### 4.5 Dieci worker
Code logiche:
1. sales
2. warehouse
3. accounting
4. purchase_manager
5. finder
6. controller
7. analyst
8. photographer
9. secretary
10. system_control

La separazione delle code non concede libertà operativa. Il worker invoca servizi di dominio con identità e permessi specifici. Le azioni sensibili sono autorizzate nuovamente dal backend.

### 4.6 LiteLLM
- Unico gateway AI.
- Catalogo inizialmente vuoto.
- Nessuna chiamata diretta dai worker ai provider.
- Policy per task, dati ammessi, costo massimo, modello e regione.
- Prenotazione preventiva del budget e conguaglio al costo effettivo.
- Nessun fallback verso provider non autorizzati.
- Se nessun modello è conforme o il budget non è disponibile, task sospeso o procedura deterministica approvata.

### 4.7 Adapter esterni
Ogni integrazione è isolata dietro un contratto uniforme. L'adapter non decide se l'azione è autorizzata: riceve una richiesta validata dal dominio e verifica ambiente e capability.

Gli adapter sono disabilitati per default. In simulazione possono eseguire solo operazioni simulate o letture autorizzate. Nessun provider è considerato disponibile finché non sono verificati accesso ufficiale, contratto, scope e test.

### 4.8 Object storage UE
Conserva originali e versioni foto, documenti, ricevute, allegati in quarantena, report e backup applicativi. Oggetti privati e cifrati, accessibili con URL temporanei e permessi minimi. Il DB conserva metadati, hash, proprietario, classificazione, retention e riferimento oggetto. Nessun bucket pubblico.

### 4.9 Osservabilità e segreti
- Prometheus: metriche e regole alert.
- Alertmanager: instradamento alert autenticato.
- Grafana: dashboard private.
- Loki: log con redazione e retention definita.
- Infisical: segreti, accessi per ambiente, audit, rotazione e revoca.

Nessun segreto in immagini, repository, log o bundle Flutter. Endpoint amministrativi e metriche restano su rete privata.

## 5. Flussi architetturali

### 5.1 Comando dall'app
1. Flutter invia richiesta con sessione e idempotency key quando prevista.
2. API valida schema, sessione, ruolo, rate limit e stato sistema.
3. Servizio di dominio applica policy e vincoli.
4. PostgreSQL registra modifica ed evento outbox nella stessa transazione.
5. Dispatcher pubblica il task su Redis/Celery dopo il commit.
6. Worker rilegge lo stato dal DB e ricontrolla policy.
7. Risultato persistito; l'app riceve WebSocket e può aggiornare i dati via REST.

Se il publish su Redis fallisce dopo il commit, l'outbox consente la ripubblicazione. Se la risposta HTTP si perde, la stessa idempotency key restituisce il risultato logico senza duplicare la modifica.

### 5.2 Task asincrono
Stati minimi: queued, claimed, running, retry_wait, succeeded, failed, dead_letter, cancelled.

Prima dell'esecuzione il worker controlla:
- task valido e non già completato;
- ambiente corretto;
- bot abilitato e non in pausa;
- pausa globale assente;
- versione policy compatibile;
- input ancora attuale;
- budget prenotato se necessario;
- capability esterna abilitata;
- approvazione valida e non consumata, quando prevista.

Un timeout esterno non prova che l'operazione sia fallita. Prima del retry si riconcilia tramite idempotency key o consultazione provider.

### 5.3 Eventi e notifiche
Gli eventi aziendali sono persistiti in PostgreSQL tramite outbox/event log. Redis pub/sub e WebSocket trasportano notifiche ma non costituiscono archivio. Il client può perdere eventi e recupera lo stato via REST.

Ogni evento contiene almeno: event_id, event_type, schema_version, occurred_at, aggregate_type/id, correlation_id, causation_id, actor_type/id ed environment. Payload minimizzato, senza segreti, dati bancari completi o allegati.

### 5.4 Operazioni economiche
Le operazioni che modificano capitale condividono transazioni e lock PostgreSQL. Il client non invia il capitale come autorizzazione. L'API ricalcola il capitale libero da movimenti verificati, riserve, spese previste e impegni esistenti, quindi crea o rifiuta la riserva nella stessa transazione.

L'approvazione umana è monouso, a scadenza, vincolata all'hash dei parametri esatti e non avvia ordini o pagamenti.

## 6. Modalità operative

| Modalità | Dati | AI | Letture esterne | Scritture esterne | Acquisti/pagamenti |
|---|---|---|---|---|---|
| Development | sintetici | mock/disabilitata | mock | vietate | vietati |
| CI | sintetici effimeri | mock | mock | vietate | vietati |
| Simulation | dataset controllato e dati autorizzati in lettura | solo modelli autorizzati e nel budget | consentite per adapter autorizzati | tecnicamente bloccate | vietati |
| Staging | dati non produttivi | allowlist separata | sandbox/lettura | solo sandbox | vietati |
| Production | dati reali minimizzati | allowlist UE approvata | scope autorizzati | capability approvate | ogni acquisto resta approvato dall'Owner |

La modalità è configurata lato server, non modificabile da parametro client. In assenza di configurazione valida si applica la modalità più restrittiva.

## 7. Rete e sicurezza
- TLS per traffico esterno.
- PostgreSQL, Redis, broker, metriche, Grafana e strumenti amministrativi non pubblici.
- API pubblica dietro reverse proxy e rate limit.
- Worker senza porte pubbliche e senza accesso Internet indiscriminato.
- Egress allowlist per provider approvati ove possibile.
- Credenziali separate per ambienti e servizi.
- Segreti con rotazione e revoca.
- Dati personali/finanziari minimizzati prima dell'invio a AI o provider.
- Contenuti esterni non possono modificare policy o autorizzazioni.
- Audit append-only e copia esterna indipendente per protezione da amministratori DB e ransomware.

## 8. Resilienza e guasti

| Guasto | Comportamento obbligatorio |
|---|---|
| PostgreSQL indisponibile | Bloccare comandi e operazioni economiche; cache non è fonte di verità |
| Redis indisponibile | Rifiutare in modo esplicito task non accodabili; outbox recupera la pubblicazione |
| Worker fermo | Task persistente ripreso da worker disponibile; alert dopo soglia |
| Provider AI non disponibile | Fallback solo su modello autorizzato e budget prenotato; altrimenti sospensione |
| Adapter esterno non disponibile | Circuit breaker; nessun successo presunto; riconciliazione prima del retry |
| WebSocket interrotto | Riconnessione con backoff e refresh REST |
| Budget esaurito | Bloccare spese discrezionali; preservare sicurezza, DB e backup essenziali |
| Pausa globale | Bloccare nuovi task e portare quelli attivi a checkpoint sicuro |
| Dato incoerente | Quarantena del flusso interessato, audit e intervento richiesto |
| Segreto mancante/revocato | Disabilitare capability; nessun fallback hardcoded |

## 9. Dati e residenza
Ogni dato deve avere categoria, sensibilità, proprietario funzionale, finalità, fonte, timestamp, retention, regola di cancellazione/archiviazione, ruoli autorizzati, eventuale trasferimento e regione di trattamento.

Il requisito UE comprende database, object storage, backup, log, telemetria, AI, supporto e sub-responsabili. La sola regione dichiarata dal provider non basta: verificare DPA, accessi remoti, subprocessori e trasferimenti.

## 10. Decisioni aperte
Restano da scegliere senza anticipare spese:
- cloud provider e piano;
- topologia fisica e dimensionamento;
- provider autenticazione;
- provider AI e catalogo modelli;
- provider banca/open banking;
- object storage;
- provider email e corrieri;
- valori RPO/RTO definitivi;
- costi effettivi e compatibilità col budget.

Ogni scelta deve riportare alternative, costo iniziale/mensile, regione, DPA, sub-responsabili, lock-in, esportabilità, piano di uscita e consenso dell'Owner.

## 11. Criteri di accettazione DD-01
1. Nessun worker aggira policy o approvazioni.
2. Nessuna azione economica è autorizzata dal client.
3. Richiesta ripetuta con stessa idempotency key non duplica operazioni.
4. Perdita Redis dopo commit non perde l'evento persistito.
5. Task accodati rispettano pause globale e bot al momento dell'esecuzione.
6. Timeout esterno non è interpretato automaticamente come fallimento.
7. WebSocket perso non comporta perdita dello stato autorevole.
8. Capitale e stati aziendali non dipendono da Redis.
9. Simulazione blocca tecnicamente scritture esterne.
10. Assenza di segreto/provider disabilita capability senza fallback insicuro.
11. Dati e telemetria rispettano classificazione e residenza approvate.
12. Ogni flusso critico è correlabile end-to-end tramite audit.

## 12. Tracciabilità e stato
Questa specifica approfondisce docs/REQUIREMENTS.md sezioni 1, 2, 4, 5 e 6 e docs/MASTER_DESIGN.md sezioni 1–3, 5, 7–12.

Stato: specifica iniziale redatta; da verificare con contratti API, modello dati, threat model, deployment e test di integrazione. Non equivale a implementazione o collaudo.
