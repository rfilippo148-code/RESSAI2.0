# DD-04 — Contratti API REST, WebSocket ed eventi

Versione: 0.1
Stato: specifica logica iniziale
Riferimenti: DD-01, DD-02, DD-03, docs/REQUIREMENTS.md.

## 1. Obiettivo
Definire regole uniformi per comunicazione app/backend, integrazioni interne ed eventi. Gli endpoint effettivi saranno allineati al codice e versionati; questa specifica non dichiara che tutte le route siano già implementate.

## 2. Regole generali
- Prefisso API versionato: /api/v1.
- JSON UTF-8; timestamp ISO 8601 UTC; importi stringa decimale o schema Decimal, mai float.
- ID UUID; codici valuta ISO 4217.
- Error response uniforme: code, message, correlation_id, details minimizzati.
- Paginazione cursor-based per elenchi potenzialmente grandi.
- Filtri e ordinamento con allowlist server-side.
- Limiti dimensione body e rate limit per identità/endpoint.
- Nessun segreto o dato bancario completo in risposta.
- REST è fonte per lo stato corrente; WebSocket notifica cambiamenti.
- Operazioni mutative accettano Idempotency-Key dove previsto.
- Le route sensibili richiedono sessione valida, MFA recente se policy lo impone e autorizzazione server-side.

## 3. Convenzioni request/response
Header standard:
- Authorization: Bearer <access_token>
- X-Correlation-ID: identificativo opaco opzionale, validato o generato dal server.
- Idempotency-Key: obbligatorio per comandi mutativi soggetti a retry.
- If-Match/ETag o expected_version per aggiornamenti concorrenti quando applicabile.

Risposta positiva include data, request_id e server_time. Le liste includono items, next_cursor e has_more. Non esporre stack trace o dettagli interni.

Errori standard:
| HTTP | Codice applicativo | Significato |
|---|---|---|
| 400 | validation_error | Input non valido |
| 401 | unauthenticated | Sessione assente/non valida |
| 403 | forbidden | Identità autenticata ma non autorizzata |
| 404 | not_found | Risorsa non disponibile per quel perimetro |
| 409 | state_conflict | Stato/versione/idempotenza in conflitto |
| 410 | expired | Risorsa o approvazione scaduta |
| 422 | policy_denied | Regola di dominio non soddisfatta |
| 429 | rate_limited | Limite richieste raggiunto |
| 503 | dependency_unavailable | Dipendenza essenziale indisponibile |

Non rivelare se una risorsa esiste quando ciò consente enumerazione non autorizzata.

## 4. Famiglie endpoint

I percorsi seguenti sono contratti logici proposti. Prima di aggiungerli al codice verificare le route esistenti, evitare duplicati e mantenere compatibilità.

### 4.1 Sessione e sicurezza
- GET /session
- POST /session/logout
- GET /devices
- DELETE /devices/{device_id}
- GET /security/events
- POST /security/lockdown (Owner, MFA recente)
- POST /security/resume (Owner, motivazione, controlli superati)

Il provider esterno di autenticazione gestirà login/passkey/MFA; RESSAI gestisce sessioni e autorizzazioni interne.

### 4.2 Dashboard e sistema
- GET /dashboard/summary
- GET /system/status
- GET /system/alerts
- POST /system/alerts/{alert_id}/acknowledge
- GET /system/activity
- GET /system/health (solo health pubblico minimale)
- GET /metrics (solo rete privata)

### 4.3 Bot e task
- GET /bots
- GET /bots/{bot_code}
- PUT /bots/{bot_code}/enabled
- POST /bots/{bot_code}/pause
- POST /bots/{bot_code}/resume
- GET /bots/{bot_code}/runs
- GET /tasks/{task_id}
- POST /tasks/{task_id}/cancel

Attivare un bot abilita la sua disponibilità operativa ma non concede ordini, pagamenti o scritture esterne. Ogni task ricarica policy e stato al momento dell'esecuzione.

### 4.4 Opportunità e valutazioni
- GET /opportunities
- GET /opportunities/{opportunity_id}
- GET /opportunities/{id}/evidence
- GET /opportunities/{id}/risk-assessment
- GET /opportunities/{id}/analysis
- POST /opportunities/{id}/refresh-checks

Un refresh può interrogare soltanto fonti autorizzate e deve rispettare rate limit e budget.

### 4.5 Acquisti e approvazioni
- GET /purchase-requests
- POST /purchase-requests
- GET /purchase-requests/{id}
- POST /purchase-requests/{id}/approve
- POST /purchase-requests/{id}/reject
- POST /purchase-requests/{id}/revoke

Approve richiede Owner, MFA recente secondo policy, Idempotency-Key e expected_version. Il server ricontrolla hash parametri, prezzo, venditore, quantità, rischio, scadenza e capitale nella stessa transazione della riserva. Nessuna route invia ordine o pagamento.

### 4.6 Contabilità
- GET /accounting/summary
- GET /accounting/movements
- POST /accounting/movements/{id}/classify
- POST /accounting/movements/{id}/exclude
- GET /accounting/capital
- GET /accounting/reserves
- GET /accounting/reports

Le route di classificazione non trasformano automaticamente un movimento dubbio in aziendale. Ogni scelta conserva attore e prova.

### 4.7 Magazzino e vendite
- GET /products
- POST /products
- GET /products/{id}
- GET /inventory
- POST /inventory/{id}/confirm-receipt
- POST /inventory/{id}/report-issue
- GET /listings
- POST /listings/{id}/submit-for-approval
- GET /orders
- GET /orders/{id}
- GET /shipments/{id}

Pubblicazione, modifiche e azioni marketplace sono abilitate soltanto se capability e approvazioni sono disponibili.

### 4.8 Segreteria
- GET /messages
- GET /messages/{id}
- POST /messages/{id}/approve
- POST /messages/{id}/reject
- GET /attachments/{id}/status
- POST /quarantine/{id}/release (Owner e policy specifica)

La release da quarantena non equivale a fiducia assoluta: può richiedere scansione ripetuta e sandbox.

### 4.9 Configurazione e costi
- GET /settings
- GET /budgets
- GET /costs/usage
- POST /budgets/change-request
- POST /infrastructure/upgrade-request

Richieste di aumento sono preventivi in attesa di consenso, non modificano il limite.

## 5. Contratto di approvazione
Request logica:
- purchase_request_id
- expected_version
- displayed_parameter_hash
- confirmation: true
- idempotency_key

Il client non invia un campo role, owner_id, capitale autorizzato o stato approvato. Il backend determina l'identità dalla sessione e ricalcola tutte le condizioni.

La risposta riporta approval_id, stato, importo riservato, valuta, scadenza e messaggio esplicito: autorizzazione registrata; nessun ordine o pagamento inviato.

## 6. WebSocket
Endpoint logico: /api/v1/events/ws.

Autenticazione tramite meccanismo sicuro documentato, mai token in query string. Canali/eventi filtrati per identità e permessi.

Envelope:
- event_id
- event_type
- schema_version
- occurred_at
- correlation_id
- aggregate_type
- aggregate_id
- payload minimizzato.

Eventi iniziali:
- bot.status_changed
- task.completed / task.failed
- opportunity.updated
- purchase_request.pending / approved / rejected / expired
- capital.updated
- inventory.updated
- order.updated
- system.alert_firing / acknowledged / resolved
- security.incident
- budget.threshold_reached

Il client conferma/ricorda l'ultimo event_id. Dopo disconnessione o gap ricarica lo stato via REST; non presume consegna exactly-once. Il server applica heartbeat, limiti connessioni e revoca sessione.

## 7. Webhook in ingresso
Ogni webhook:
- endpoint dedicato per provider e ambiente;
- firma verificata con segreto separato;
- timestamp e protezione replay;
- dimensione e schema limitati;
- event ID deduplicato;
- payload originale conservato solo se necessario e con retention;
- elaborazione asincrona via outbox;
- audit e risposta rapida al provider.

Se firma o schema non sono validi, rifiuto e alert secondo soglia. Nessun webhook può approvare acquisti.

## 8. Versionamento e compatibilità
- API major version nel path.
- Campi opzionali possono essere aggiunti in modo compatibile.
- Rimozioni/semantiche incompatibili richiedono nuova major e periodo di migrazione.
- Eventi hanno schema_version indipendente.
- Flutter gestisce versioni minime supportate e messaggio aggiornamento obbligatorio per incompatibilità di sicurezza.
- Contratti OpenAPI generati dal backend e verificati in CI.

## 9. Test e criteri di accettazione
- Ogni endpoint sensibile ha test 401, 403, 404, 409 e policy.
- Idempotency-Key duplicata non duplica effetti.
- Payload non validi non raggiungono worker.
- Nessun campo client può impostare ruolo o capitale autorizzato.
- Approvazione con hash/versione errati è rifiutata.
- WebSocket revocato perde accesso.
- Eventi duplicati o fuori ordine non corrompono stato.
- Webhook non firmato o ripetuto è rifiutato/deduplicato.
- Errori non espongono stack trace o segreti.
- OpenAPI e client sono compatibili nella pipeline CI.

## 10. Decisioni aperte
Schema definitivo access token del provider, modalità WebSocket sicura, formato cursori, politica ETag, retention webhook e catalogo completo codici errore. Da allineare alle route effettive prima dell'implementazione.
