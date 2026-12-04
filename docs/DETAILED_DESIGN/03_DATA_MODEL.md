# DD-03 — Modello dati e database RESSAI

Versione: 0.1
Stato: specifica logica iniziale
Riferimenti: docs/REQUIREMENTS.md, docs/MASTER_DESIGN.md, DD-01 e DD-02.

## 1. Obiettivo
Definire il modello logico autorevole. I nomi fisici delle tabelle possono evolvere con migrazioni, ma integrità, provenienza, stati e vincoli qui descritti devono essere preservati.

PostgreSQL è la fonte di verità. Redis, cache, WebSocket e task Celery non sostituiscono record persistenti.

## 2. Convenzioni
- Identificativi: UUID generati lato server.
- Timestamp: UTC, memorizzati con timezone; la UI li converte in locale.
- Denaro: NUMERIC/Decimal, mai float binario.
- Valuta: codice ISO 4217 esplicito su ogni importo.
- Quantità: DECIMAL se il prodotto lo richiede, altrimenti intero.
- Stati: enum o stringhe validate centralmente; transizioni via servizi di dominio.
- JSON: solo per payload variabili e versionati, non per sostituire relazioni o vincoli.
- Ogni record operativo importante include created_at, updated_at, version e correlation_id ove utile.
- Soft delete solo dove giustificato; audit, ledger e approvazioni non vengono cancellati per correggere errori.

## 3. Domini e entità

### 3.1 Identità e autorizzazioni
- users: account Owner e futuri operatori.
- roles, permissions, role_permissions: ruoli e permessi nominativi.
- user_sessions: sessioni, device, scadenza, revoca e token version.
- service_identities: identità dei bot e servizi tecnici.
- service_scopes: scope assegnati a identità specifiche.
- auth_events: accessi, MFA, recovery, sospetti e revoche.

Vincoli: nessuna identità bot può assumere ruolo Owner; sessioni revocate non sono valide; credenziali e token non sono memorizzati in chiaro.

### 3.2 Bot e orchestrazione
- bots: codice stabile, nome, enabled, stato e versione policy.
- bot_policies: policy versionate e relative approvazioni.
- bot_runs: esecuzioni aggregate con inizio/fine/esito.
- tasks: task persistenti, payload reference, stato, tentativi, priorità, schedule e lease.
- task_attempts: singoli tentativi e risultati tecnici.
- task_dependencies: dipendenze tra task.
- dead_letters: task non recuperabili e motivo.
- global_controls: pausa globale e blocchi di sicurezza.
- outbox_events: eventi da pubblicare dopo commit.
- processed_events: deduplicazione eventi ricevuti.

Vincoli: task e tentativi correlati; retry limitati; lease con scadenza; nessuna esecuzione se bot o sistema sono in pausa; policy version registrata al momento della decisione.

### 3.3 Prodotti, immagini e inventario
- products: scheda canonica del prodotto e attributi verificati.
- product_variants: taglia, colore, modello o altre varianti.
- product_identifiers: SKU, EAN/GTIN o codici esterni, con fonte.
- product_images: originale/derivata, hash, storage key, tipo, provenienza e controlli qualità.
- inventory_items: quantità posseduta e stato.
- stock_movements: entrate, uscite, rettifiche, prenotazioni e causale.
- stock_reservations: quantità riservate per ordine o canale.
- receiving_confirmations: conferma utente o segnalazione problema.

Vincoli: quantità disponibile non negativa; movimento immutabile e compensazione tramite movimento inverso; ricezione fisica non equivale a evento tracking; doppia vendita impedita da transazione/lock.

### 3.4 Ricerca e valutazione
- opportunities: opportunità canonica, stato, prodotto, piattaforma e scadenza.
- source_observations: osservazione originale con URL/riferimento, timestamp, prezzo, valuta e disponibilità.
- sellers: profilo venditore e riferimenti fonte.
- seller_evidence: prove, verifiche e timestamp.
- risk_assessments: livello, motivi, controlli, fonte e versione policy.
- analyses: scenari, costi, margini, rendimento e confidenza.
- opportunity_events: storico transizioni e motivazioni.

Vincoli: ogni dato esterno ha fonte e timestamp; osservazioni storiche non vengono sovrascritte; un'opportunità scaduta non è acquistabile; rischio alto o verifica essenziale mancante impedisce la proposta.

### 3.5 Acquisti e capitale
- purchase_requests: richiesta individuale, parametri immutabili per versione, importo massimo, valuta e scadenza.
- approvals: approvatore, hash parametri, metodo, timestamp, monouso, stato e revoca.
- capital_reservations: importo riservato, riferimento richiesta e stato.
- capital_accounts: saldi logici per categorie, senza confonderli con conto bancario.
- financial_movements: movimenti importati o inseriti, fonte, external_id, stato verifica e classificazione.
- financial_allocations: collegamento tra movimento e causale aziendale.
- reserves: riserve fiscali, sicurezza e crescita.
- planned_expenses: spese previste, scadenza, importo e stato.
- budget_periods: limiti AI e infrastruttura per periodo.
- budget_reservations: prenotazioni costo previste.
- budget_usage: costi effettivi e conguagli.

Vincoli: importi Decimal; idempotenza su provider + external_id; movimenti non verificati esclusi dal capitale libero; capitale libero calcolato dal ledger e impegni attivi; approvazione individuale; riserva non rilasciata in caso di esito incerto.

### 3.6 Vendite e marketplace
- marketplace_accounts: account collegato, provider, ambiente e capability.
- listings: annuncio canonico e stato per canale.
- listing_versions: contenuti e prezzo pubblicati o proposti.
- marketplace_events: eventi webhook/polling con deduplicazione.
- sales_orders: ordini verificati, piattaforma e riferimenti esterni.
- order_lines: prodotti, quantità, prezzo e valuta.
- shipments: tracking, corriere, stato e prove.
- return_cases: resi, reclami e rimborsi con approvazioni.
- offer_events: offerte ricevute, risposte e soglie applicate.

Vincoli: external_id univoco per provider/account; stato ordine distinto dallo stato pagamento e spedizione; sincronizzazione annunci solo con capability ufficiale; pubblicazione richiede gate di approvazione definito.

### 3.7 Segreteria
- messages: mittente, destinatari, canale, contenuto protetto o riferimento sicuro, stato e classificazione.
- message_attachments: metadati, hash, storage key, scansione e MIME.
- quarantined_items: motivo, risultato scansione e rilascio autorizzato.
- message_approvals: approvazione per contenuto/destinatari/versione.
- send_attempts: tentativi, idempotency key, provider ID e risultato.
- sender_reputation_checks: controlli mittente e timestamp.
- link_checks: URL normalizzato, risultato e timestamp.

Vincoli: invio idempotente; contenuto o destinatari cambiati invalidano approvazione; allegati non scansionati non vengono aperti da processi fidati; timeout invio richiede riconciliazione provider prima del retry.

### 3.8 Sistema, audit e osservabilità
- audit_events: eventi append-only con sequenza, hash e riferimenti.
- security_incidents: classificazione, evidenze, stato e contenimento.
- system_alerts: fingerprint, severità, firing/ack/resolved e storico.
- integration_health: stato e ultima verifica di ogni adapter.
- backup_runs: tipo, destinazione logica, checksum, stato e durata.
- restore_tests: backup sorgente, ambiente isolato, esito e prove.
- cost_events: consumo per servizio e periodo.

Vincoli: audit non aggiornabile/cancellabile dall'app; alert deduplicati per fingerprint; backup non valido finché checksum e restore richiesti non sono verificati.

## 4. Relazioni principali

- User 1:N UserSession.
- Bot 1:N BotRun e Task.
- Task 1:N TaskAttempt.
- Product 1:N Variant, Image, InventoryItem e Listing.
- Opportunity 1:N SourceObservation, RiskAssessment e Analysis.
- PurchaseRequest 1:0..1 Approval e 1:N CapitalReservation per eventuali versioni/compensazioni controllate.
- FinancialMovement N:M causali aziendali tramite FinancialAllocation.
- SalesOrder 1:N OrderLine e Shipment.
- Message 1:N Attachment, Approval e SendAttempt.
- AuditEvent riferisce actor e risorsa senza dipendere dalla loro permanenza fisica.
- OutboxEvent è creato nella stessa transazione della modifica che rappresenta.

Le relazioni N:M devono usare tabelle associative con vincoli e timestamp, non array di ID in JSON.

## 5. Stati e transizioni

Le transizioni sono eseguite da servizi di dominio con controllo dello stato corrente e lock/versioning.

| Aggregato | Stati principali |
|---|---|
| Bot | disabled, ready, running, degraded, paused, quarantined, error |
| Task | queued, claimed, running, retry_wait, succeeded, failed, dead_letter, cancelled |
| Opportunity | discovered, checking, blocked, needs_review, validated, analyzed, selected, expired, rejected |
| PurchaseRequest | draft, pending, approved, rejected, expired, revoked |
| CapitalReservation | active, consumed, released, expired, disputed |
| Product/Inventory | expected, received_pending_confirmation, available, reserved, sold, shipped, delivered, issue, returned, quarantined |
| Listing | draft, pending_approval, ready, published, paused, sold, removed, error |
| Message | received, scanning, quarantined, draft, pending_approval, approved, sending, sent, failed |
| Alert | firing, acknowledged, resolved |

Transizioni non previste vengono rifiutate. Correzioni di eventi finanziari o stock si fanno con storni/movimenti compensativi, non riscrivendo lo storico.

## 6. Integrità transazionale

### 6.1 Capitale
Il calcolo capitale libero e la creazione/rilascio di riserve devono usare la stessa transazione e un lock coerente. La formula logica è:

capitale libero = liquidità aziendale verificata
- riserve attive
- spese previste non già contabilizzate
- acquisti approvati/riservati non ancora riconciliati.

La contabilità deve evitare doppio conteggio tra riserva e movimento effettivo: quando la spesa viene contabilizzata, la riserva si consuma o viene riconciliata nella stessa transazione.

### 6.2 Inventario
Una vendita confermata riserva atomicamente quantità. Due eventi concorrenti non possono vendere lo stesso pezzo. Eventi duplicati vengono deduplicati con provider/account/event ID e idempotency key.

### 6.3 Eventi
Outbox event creato nella stessa transazione dei dati. Dispatcher pubblica almeno una volta; consumer idempotente deduplica. Non assumere delivery exactly-once da Redis/Celery.

## 7. Indici e vincoli minimi
- Unique: provider/account/external_id per record esterni.
- Unique: idempotency_key per scope e operazione.
- Unique: event_id per outbox/consumer.
- Check: amount >= 0 dove semanticamente richiesto; currency formato valido.
- Check: quantity >= 0 per disponibilità.
- Foreign key per relazioni transazionali.
- Index su status, created_at, due_at, provider IDs, correlation_id e chiavi di ricerca.
- Indici parziali per task attivi, riserve attive e richieste pending.
- Audit e ledger con permessi DB separati e trigger di protezione.
- Concorrenza ottimistica tramite version o lock pessimista dove la contabilità lo richiede.

Gli indici esatti saranno validati con query reali e piani EXPLAIN; non creare indici duplicati o inutili.

## 8. Provenienza, privacy e retention
Ogni dato esterno conserva fonte, timestamp acquisizione, eventuale data di validità, metodo e livello di verifica. I dati personali sono minimizzati e cifrati secondo classificazione.

Le retention non sono tutte uguali: backup tecnici 90 giorni come requisito iniziale; documenti fiscali/amministrativi secondo obblighi applicabili; log tecnici secondo policy; messaggi e allegati secondo finalità e obblighi. La cancellazione deve rispettare legal hold, audit e obblighi legali. Definire i periodi definitivi con consulenza competente prima della produzione.

## 9. Migrazioni
- Ogni modifica schema usa migrazione versionata.
- Migrazioni forward-only per ambienti condivisi, con piano di rollback logico o restore documentato.
- Backup prima delle migrazioni distruttive.
- Test migrazione da versione precedente e database vuoto.
- Nessuna migrazione automatica non revisionata in produzione.
- Seed separato da migrazioni; nessun dato reale nei seed CI.

## 10. Test e criteri di accettazione
- Import ripetuto di un movimento non crea duplicati.
- Movimenti non verificati non incrementano capitale libero.
- Due approvazioni concorrenti non superano il capitale.
- Riserva contabilizzata non viene sottratta due volte.
- Quantità inventario non diventa negativa sotto concorrenza.
- Eventi marketplace duplicati non duplicano vendite.
- Correzioni ledger/stock producono storni tracciati.
- Audit non è modificabile o cancellabile tramite API applicativa.
- Outbox sopravvive a crash tra commit e publish.
- Allegato in quarantena non è accessibile ai worker ordinari.
- Migrazioni funzionano su DB vuoto e versione precedente.
- Ogni dato finanziario ha valuta, fonte e stato di verifica.

## 11. Decisioni aperte
Schema fisico definitivo, cifratura a livello campo per dati sensibili, partizionamento storico, retention per ciascuna categoria, archivio esterno WORM, strategia PITR e modalità di export per commercialista.

Stato: modello logico iniziale; va confrontato con i modelli SQLAlchemy e le migrazioni esistenti prima di implementare nuove tabelle.
