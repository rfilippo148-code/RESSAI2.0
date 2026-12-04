# DD-05 — Orchestrazione, task e worker dei dieci bot

Versione: 0.1
Stato: specifica logica iniziale
Riferimenti: DD-01, DD-02, DD-03, DD-04, docs/REQUIREMENTS.md.

## 1. Obiettivo
Definire come RESSAI pianifica, assegna, esegue, controlla e riconcilia il lavoro asincrono dei dieci bot, garantendo isolamento, tracciabilità, pause, limiti di costo e nessun effetto esterno non autorizzato.

## 2. Componenti
- Scheduler: crea task ricorrenti e task su evento.
- Task service: persiste richiesta, stato, priorità e dipendenze.
- Transactional outbox: rende affidabile il passaggio DB -> broker.
- Dispatcher: pubblica messaggi sulle code.
- Redis/Celery: trasporto e distribuzione.
- Worker dedicati: un processo/queue per bot, scalabili separatamente.
- Domain services: applicano regole aziendali e transazioni.
- Policy engine: autorizza ogni task e ogni capability.
- Result handler: persiste esiti e genera eventi.
- Dead-letter handler: mette in quarantena task non recuperabili.

## 3. Code logiche
| Bot | Coda | Tipi task esemplificativi |
|---|---|---|
| Vendite | sales | listing_draft, price_review, order_sync, offer_review |
| Magazzino | warehouse | inventory_reconcile, receipt_prompt, stock_reserve |
| Contabilità | accounting | import_statement, classify_movement, reconcile_ledger, monthly_report |
| Gestore Acquisti | purchase_manager | opportunity_bundle, capital_refresh, purchase_request_draft |
| Cercatore | finder | source_scan, listing_observation, opportunity_deduplicate |
| Controllore | controller | seller_check, authenticity_review, risk_refresh |
| Analista | analyst | cost_calculation, pricing_scenarios, turnover_estimate |
| Fotografo | photographer | image_ingest, image_process, image_quality_check |
| Segreteria | secretary | message_scan, attachment_quarantine, draft_message, send_reconcile |
| Controllo Sistema | system_control | health_check, backup_verify, consistency_check, incident_diagnosis |

Le code sono isolate per evitare che un bot monopolizzi tutti i worker. Task urgenti di sicurezza hanno priorità controllata e non possono essere soppressi da attività commerciali.

## 4. Contratto del task
Ogni task persistito contiene:
- task_id e task_type;
- bot_code e policy_version;
- schema_version del payload;
- aggregate_type/id;
- payload minimizzato o riferimento a dati persistiti;
- correlation_id e causation_id;
- idempotency_key;
- priority e queue;
- scheduled_at, deadline_at;
- status, attempt_count, max_attempts;
- lease_owner, lease_expires_at;
- created_at, started_at, completed_at;
- result_reference o error_code;
- cost_reservation_id, se applicabile;
- environment e simulation flag derivati da configurazione server.

Il payload non è un contenitore per segreti o allegati. I file viaggiano tramite riferimenti autorizzati.

## 5. Ciclo di vita
1. Un servizio di dominio crea task e outbox nella stessa transazione.
2. Dispatcher pubblica l'evento dopo commit.
3. Worker riceve il riferimento task, non si fida del payload del broker.
4. Worker acquisisce lease/claim atomico dal DB.
5. Ricarica dati e versione policy.
6. Verifica bot attivo, pause, ambiente, permessi, scadenza, dipendenze e budget.
7. Esegue un solo passo delimitato, con timeout.
8. Registra risultato, audit e nuovo evento nella transazione.
9. Se serve un passo successivo, crea un nuovo task esplicito.
10. Il task termina in stato terminale o retry_wait/dead_letter.

Il worker non modifica direttamente tabelle di altri domini senza passare dai relativi servizi di dominio.

## 6. Stati e transizioni
queued -> claimed -> running -> succeeded
queued/claimed/running -> retry_wait -> queued
queued/claimed -> cancelled
running -> failed oppure dead_letter dopo tentativi esauriti
Ogni transizione registra timestamp, motivo e actor tecnico.

Un lease scaduto può essere recuperato da un worker diverso soltanto dopo aver verificato che il precedente non abbia completato un effetto esterno. Per gli adapter, prima si consulta lo stato esterno/idempotency key.

## 7. Retry, timeout e circuit breaker
- Retry soltanto per errori classificati transitori.
- Backoff esponenziale con jitter e massimo tentativi per tipo task.
- Errori permanenti: failed senza retry.
- Rate limit provider: rispettare Retry-After e limiti contratto.
- Timeout esterno: stato uncertain/reconciliation_required, non retry cieco.
- Circuit breaker per adapter e provider AI: closed/open/half_open.
- Dead-letter per input non valido, ripetuti fallimenti o incongruenza non recuperabile.
- Ogni retry riusa la stessa idempotency key per la stessa operazione logica.

I valori numerici di timeout e retry sono specifici per adapter/task e devono essere misurati; non si applica un unico valore a tutto il sistema.

## 8. Idempotenza e concorrenza
- Chiave univoca per task/azione logica.
- Claim atomico e lease per evitare doppia esecuzione concorrente.
- Vincoli DB per impedire duplicati.
- Consumer deduplica event_id.
- Gli adapter propagano idempotency key quando il provider la supporta.
- Se il provider non supporta idempotenza, la riconciliazione precede ogni retry.
- Exactly-once non è assunto: il sistema progetta delivery at-least-once e consumer idempotenti.

## 9. Pausa e kill switch
Ogni task controlla pausa globale e pausa bot:
- prima del claim;
- prima di ogni chiamata esterna;
- prima di ogni transizione che produce effetto;
- dopo un'attesa o retry.

La pausa impedisce nuovi task. I task in corso si fermano al checkpoint sicuro. Una chiamata non interrompibile viene riconciliata; non si presume annullata. Un blocco sicurezza prevale sulla riattivazione.

## 10. Budget e limiti risorse
- Prenotare costo AI prima della chiamata.
- Rilasciare/conguagliare solo quando costo effettivo è noto.
- Budget AI condiviso 30 EUR/mese.
- Infrastruttura 20 EUR/mese, separata.
- Limiti di concorrenza per bot e provider.
- Priorità a sicurezza, contabilità essenziale, backup e salute sistema.
- Esaurimento budget: rallentare/sospendere attività discrezionali; nessuno sforamento.
- Se risorse server insufficienti: ottimizzare, ridurre task non essenziali, poi proporre upgrade; nessun aumento senza consenso.

## 11. Coordinamento tra bot
I bot non si chiamano direttamente con credenziali privilegiate. Comunicano tramite eventi e servizi di dominio.

Flusso opportunità:
Cercatore -> Controllore -> Analista -> Contabilità (capitale aggiornato) -> Gestore Acquisti -> Owner.

Flusso prodotto:
Acquisto approvato e riserva registrata -> evento di stato acquisto esterno solo se in futuro autorizzato -> ricezione tracking -> conferma Owner -> Magazzino -> Fotografo -> Vendite -> approvazione pubblicazione Owner.

Flusso vendita:
Evento ordine verificato -> prenotazione inventario atomica -> aggiornamento annunci tramite capability ufficiali -> tracking -> conferma consegna -> Contabilità.

Un evento può attivare più task, ma ogni task mantiene causation_id e correlation_id per ricostruire il flusso.

## 12. Scheduler e frequenze
Le frequenze definitive saranno configurabili, misurate e limitate da costi/rate limit. Lo scheduler:
- evita sovrapposizioni per lo stesso job;
- applica finestre temporali e quiet hours configurabili;
- usa jitter per distribuire carico;
- non avvia task se budget, connettore o sistema sono in blocco;
- registra task saltati e motivazione;
- offre esecuzione manuale Owner con stessi controlli.

Nessuna frequenza arbitraria viene fissata prima di conoscere quote API, prezzi e capacità hosting.

## 13. Osservabilità
Metriche: queue depth, oldest task age, task throughput, duration p50/p95, retries, dead-letter, lease expiry, worker heartbeat, per-bot error rate, provider latency, AI spend, task sospesi e cause.

Ogni task ha correlation ID propagato in API, DB, worker, adapter e audit. Log strutturati e redatti, senza prompt sensibili, segreti o dati bancari completi.

## 14. Test e criteri di accettazione
- Crash dispatcher dopo commit non perde task grazie all'outbox.
- Doppio publish non duplica l'effetto.
- Worker non esegue task se bot disabilitato o sistema in pausa.
- Task accodato prima della pausa viene bloccato all'esecuzione.
- Lease scaduto non causa doppio effetto.
- Timeout provider attiva riconciliazione, non retry cieco.
- Retry usa idempotency key stabile.
- Task fallito definitivamente entra in dead-letter con motivo.
- Un bot non legge code/dati fuori scope.
- Budget AI è prenotato prima della chiamata.
- Priorità sicurezza non è affamata da task commerciali.
- Correlation ID ricostruisce un flusso multi-bot.
- Simulation mode blocca le scritture esterne anche se il task viene pubblicato manualmente.

## 15. Decisioni aperte
Dimensionamento worker, concorrenza, frequenze scheduler, timeout e retry specifici, priorità formali, retention task e strategia di broker HA. Da validare su test di carico e budget infrastrutturale.

Stato: specifica iniziale; allineare ai task Celery attuali, code e modelli esistenti prima dell'implementazione.
