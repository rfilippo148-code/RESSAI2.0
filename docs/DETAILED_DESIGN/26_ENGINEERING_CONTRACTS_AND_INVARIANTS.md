# DD-26 — Contratti di dominio, stati e invarianti tecniche

Versione: 0.1  
Stato: proposta tecnica iniziale, da allineare al codice e alle migrazioni  
Riferimenti: DD-02, DD-03, DD-04, DD-05, DD-06, DD-07, DD-08, DD-13, DD-14, DD-16, DD-17, DD-21.

## 1. Scopo

Definire le regole comuni che tutti i bot, API, worker e adapter devono rispettare. I nomi e gli stati qui riportati sono contratti proposti: prima di usarli nel codice occorre confrontarli con le tabelle e gli endpoint esistenti, introdurre migrazioni e mantenere compatibilità.

## 2. Identità e autorizzazioni

Identità distinte:
- Owner umano: unica autorità per approvazioni economiche e decisioni riservate.
- Servizio backend: esegue controlli deterministici e transazioni.
- Identità bot: può invocare soltanto servizi e strumenti esplicitamente assegnati.
- Adapter esterno: identità tecnica con credenziali e scope minimi.
- Operatore tecnico: accesso infrastrutturale separato, non equivale a consenso commerciale.

Invarianti:
1. Nessun bot può impersonare l'Owner.
2. Nessun modello AI può approvare acquisti, modificare budget, cambiare policy, rilasciare riserve o inviare pagamenti.
3. L'API verifica ruolo e scope sul server; il client non è una barriera di sicurezza.
4. MFA obbligatoria per approvazioni e operazioni sensibili prima di abilitarle in produzione.
5. Token revocati, account disabilitati o sessioni scadute non possono eseguire comandi.
6. Un'autorizzazione di acquisto è monouso, limitata a una richiesta immutabile e con scadenza.

## 3. Stati canonici proposti

### 3.1 Opportunità
`discovered → normalized → under_review → eligible | needs_review | blocked | expired`

- `eligible`: controlli obbligatori superati e dati freschi.
- `needs_review`: informazione incompleta o rischio medio.
- `blocked`: rischio alto, violazione policy o perdita oltre soglia.
- `expired`: prezzo/disponibilità oltre TTL o offerta terminata.

### 3.2 Richiesta acquisto
`draft → pending_approval → approved | rejected | expired | invalidated`

Dopo `approved`, il record approvato non si modifica. Qualunque variazione sostanziale genera una nuova versione e una nuova richiesta.

### 3.3 Riserva capitale
`reserved → consumed | released | disputed`

- `consumed`: spesa riconciliata.
- `released`: nessun effetto esterno pendente e importo liberabile.
- `disputed`: esito esterno incerto; capitale non liberabile.
- Il rilascio richiede prova e audit.

### 3.4 Task worker
`queued → running → succeeded | retry_wait | failed | dead_letter | cancelled`

Ogni task ha:
- task_id, bot_code, correlation_id, idempotency_key;
- payload_schema_version;
- created_at, deadline_at, attempt;
- policy_version e simulation_mode;
- actor/service identity;
- outcome e audit reference.

### 3.5 Invio comunicazione
`draft → pending_approval | queued → sending → sent | failed | uncertain | quarantined`

- `uncertain` non deve generare un reinvio automatico.
- Invio duplicato prevenuto da chiave idempotenza stabile.
- Contenuto e destinatario approvati devono essere immutabili dopo il consenso.

### 3.6 Articolo a magazzino
`expected → received_pending_confirmation → available → reserved_for_sale → sold`
Eccezioni: `issue_reported`, `quarantined`, `returned`, `written_off`.

La ricezione fisica richiede conferma umana; tracking consegnato non equivale a ricezione verificata.

## 4. Contratto di approvazione acquisto

Campi minimi congelati:
- request_id e version;
- seller_id/source_id e URL osservato;
- product_id, variante e condizione;
- quantità;
- prezzo articolo, spedizione, commissioni e totale massimo;
- valuta e tasso FX/versione, se mai supportato;
- indirizzo/destinazione autorizzata, se rilevante;
- evidenze, timestamp e hash;
- scadenza;
- esito Controllore e Analista con versione policy;
- capitale libero verificato e timestamp;
- Owner, MFA/sessione e timestamp approvazione.

Invarianti:
1. L'approvazione si riferisce all'hash esatto dei campi.
2. Prezzo superiore, venditore diverso, quantità/variante diversa, spese maggiori o dati scaduti invalidano il consenso.
3. Selezione multipla = N richieste distinte = N consensi distinti.
4. Verifica capitale, creazione approvazione e riserva avvengono in una sola transazione serializzabile o protetta da lock coerente.
5. Il flusso si conclude con `approved_authorization_recorded`, non con ordine o pagamento.
6. Nessun retry esterno è consentito perché l'approvazione è stata registrata.

## 5. Idempotenza e consegna eventi

- Ogni comando che può produrre scritture ha idempotency key obbligatoria.
- La stessa chiave con stesso payload restituisce il risultato originario.
- La stessa chiave con payload diverso genera conflitto e audit.
- Eventi pubblicati usano outbox transazionale: la scrittura di dominio e l'evento da consegnare vengono salvati nella stessa transazione.
- Consumer mantengono inbox/deduplica per event_id.
- WebSocket è canale di notifica, non fonte autorevole: dopo reconnect il client recupera lo stato da REST.
- Eventi possono essere duplicati o fuori ordine; il client usa event_id/version/occurred_at e non applica regressioni di stato.
- Timeout di un adapter produce stato incerto finché la riconciliazione non prova l'esito.

## 6. Errori e retry

Retry automatico solo per errori transitori identificati e operazioni idempotenti.
- Retry con backoff esponenziale e jitter.
- Limite tentativi e deadline per task.
- Circuit breaker per provider instabile.
- Dead-letter per errori permanenti o tentativi esauriti.
- Nessun retry per autorizzazioni negate, policy block, dati invalidi o prezzo variato.
- Nessun retry cieco per invio email, ordine, pagamento o creazione etichetta quando l'esito è incerto.
- Ogni retry conserva correlation_id e crea attempt distinto.

## 7. Modalità simulazione e kill switch

La modalità simulazione è una policy server-side, non un semplice parametro del client/task.
- In ambienti sviluppo/test, adapter reali non ricevono credenziali reali.
- In simulazione, ogni adapter usa mock/sandbox o rifiuta la chiamata.
- In produzione, la modalità reale richiede flag globale, capability specifica, adapter abilitato e autorizzazione valida.
- Kill switch globale e per bot controllati lato backend prima dell'enqueue e immediatamente prima dell'effetto esterno.
- La pausa cancella o invalida i task pendenti; i worker verificano nuovamente lo stato prima di agire.
- L'attivazione di un bot rende disponibile il servizio, non concede accesso agli effetti esterni.

## 8. Denaro, precisione e budget

- Importi monetari con Decimal/Numeric, mai float binario.
- Ogni importo ha valuta esplicita.
- Arrotondamento definito per valuta e tipo di operazione.
- I calcoli AI e infrastruttura sono distinti dal capitale commerciale.
- Budget mensili con prenotazione prima della spesa, costo effettivo dopo, riconciliazione in caso di esito incerto.
- Un costo incerto mantiene la prenotazione.
- Superamento budget non può essere risolto aumentando il limite automaticamente.
- Ogni modifica al tetto richiede Owner approval, audit e nuova versione di policy.

## 9. Dati, audit e versionamento

- Timestamp persistiti in UTC; visualizzazione nel fuso dell'utente.
- Ogni entità operativa ha created_at, updated_at, version e correlation_id dove applicabile.
- Dati originali di fonte conservati separatamente da normalizzazioni e stime.
- Modifiche contabili tramite storni/nuovi eventi, non cancellazione silenziosa.
- Log e audit non devono contenere segreti o dati personali non necessari.
- Schemi API ed eventi hanno versione esplicita.
- Migrazioni DB sono forward-only in ambienti condivisi; rollback tramite migrazione correttiva e backup verificato.

## 10. Criteri di accettazione

1. Un bot non può chiamare tool non assegnati.
2. Un LLM non può produrre una approvazione valida o alterare una soglia.
3. Replay dello stesso comando non crea effetti duplicati.
4. Stessa chiave con payload diverso viene rifiutata.
5. WebSocket perso non causa perdita dello stato: REST riallinea il client.
6. Prezzo o venditore modificato invalida la richiesta.
7. Due acquisti concorrenti non superano capitale libero.
8. Kill switch blocca task già in coda prima dell'effetto esterno.
9. Timeout con esito incerto mantiene riserva e non ritenta ciecamente.
10. Simulazione non può inviare comunicazioni, ordini o pagamenti reali.
11. Ogni transizione non consentita è rifiutata e auditata.
12. Restore del database mantiene coerenza di ledger, audit e idempotenza.

## 11. Decisioni e verifiche aperte

- Mappare questi stati ai valori già presenti in `models.py` e alle migrazioni, senza rinominare enum in modo incompatibile.
- Definire livello di isolamento PostgreSQL e strategia lock per approvazioni e capitale.
- Definire formato standard event envelope e schema registry.
- Decidere outbox/inbox e retention eventi.
- Definire MFA e recovery.
- Definire scadenze/TTL per fonti e offerte.
- Formalizzare kill switch globale e per bot nel database e nei worker.
- Definire test di contratto per ciascun adapter.
