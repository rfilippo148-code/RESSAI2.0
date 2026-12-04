# DD-34 — Backlog tecnico eseguibile e criteri di completamento

Versione: 0.1  
Stato: backlog iniziale derivato dalla revisione statica; priorità da mantenere  
Riferimenti: DD-24, DD-28…DD-33.

## 1. Regole

Questo backlog trasforma i gap in lavoro verificabile. Ogni ticket deve avere codice, migrazione se necessaria, test, documentazione e prova CI. Non si apre una capability esterna solo per completare un ticket. L'ordine P0→P3 è vincolante salvo incidente di sicurezza.

## 2. Epic P0 — Approvazioni, capitale e kill switch

### P0-01 — Hash canonico richiesta acquisto
- Aggiungere schema/versione della richiesta e canonical JSON stabile.
- Hash includente venditore, fonte, prodotto, variante, condizione, quantità, prezzo, spese, totale, valuta, prove, rischio, analisi, capitale snapshot e scadenza.
- Persistenza hash e version.
- Test: qualsiasi variazione materiale produce hash diverso; ordinamento JSON non cambia hash.

### P0-02 — Approvazione con expected version
- Richiedere expected_version e hash mostrato.
- Verificare hash e stato corrente lato server.
- Rifiutare richieste stale o scadute.
- Test: replay, doppio click, version conflict, hash mismatch.

### P0-03 — MFA recente
- Definire adapter di autenticazione, senza scegliere provider in anticipo.
- Conservare assurance level e timestamp MFA della sessione.
- Richiedere MFA recente per approvazione, lockdown/resume e modifiche sensibili.
- Test: sessione senza MFA, MFA scaduta, recovery, revoca device.

### P0-04 — Riserva capitale atomica
- Modellare riserva con stato active/consumed/released/disputed.
- Nella stessa transazione verificare capitale, approvare e creare riserva.
- Definire riconciliazione spesa effettiva senza doppio conteggio.
- Test concorrenti con capitale sufficiente per un solo acquisto.

### P0-05 — Kill switch server-side
- Stato globale e per bot persistito.
- Verifica prima di enqueue, claim e ogni effetto.
- Pausa invalida lease/task non iniziati; task in corso devono controllare prima di agire.
- Test: task già in coda, retry, worker riavviato, stato cache stale.

### P0-06 — Audit e idempotenza
- Idempotency store con scope, payload hash e response reference.
- Conflitto se stessa key usata con payload differente.
- Audit di approvazione, riserva, rilascio, lockdown e modifica policy.
- Test manomissione, replay, crash tra commit e risposta.

## 3. Epic P1 — Fondazione workflow

### P1-01 — Outbox/inbox
- Tabelle outbox e processed events.
- Inserimento evento nella transazione di dominio.
- Dispatcher retry-safe e consumer deduplica.
- Test crash prima/dopo publish e eventi duplicati/fuori ordine.

### P1-02 — Opportunità e prove
- Tabelle opportunities, source_observations, sellers, seller_evidence, risk_assessments, analyses.
- Provenienza, timestamp, valid_until, hash e stato.
- Test duplicati, fonte stale, osservazioni immutabili.

### P1-03 — Prodotti e stock ledger
- Tabelle products, variants, images, inventory_items, stock_movements, stock_reservations.
- Ricezione solo su conferma Owner.
- Prenotazione stock atomica.
- Test oversell e correzioni compensative.

### P1-04 — Task lifecycle
- Persistenza task, lease, attempts, retry, dead-letter e cancellation.
- Policy version registrata per ogni esecuzione.
- Test worker crash, lease scaduta e retry duplicato.

### P1-05 — Event contracts
- Implementare envelope DD-33.
- Versionare schema e consumer.
- REST come fonte stato, WebSocket come notifica.
- Test reconnect e gap di eventi.

## 4. Epic P2 — Workflow interni simulati

- Cercatore: connettori mock, fonti consentite, normalizzazione e deduplica.
- Controllore: checklist e stati LOW/MEDIUM/HIGH/UNVERIFIED.
- Analista: costi completi e scenari Decimal.
- Gestore Acquisti: confronto, richieste e approvazioni simulate.
- Contabilità: import mock, classificazione, riconciliazione e report.
- Magazzino: ricezione, stock e prenotazioni.
- Fotografo: pipeline immagini, originali immutabili e qualità.
- Vendite: annunci e ordini simulati.
- Segreteria: messaggi mock, scansione mock, quarantena e invio simulato.
- Controllo Sistema: metriche, alert, runbook e recovery drill.

Ogni workflow deve funzionare senza account esterni e senza effetti reali.

## 5. Epic P2 — Flutter

- DTO tipizzati per endpoint.
- Stato offline/stale/error/conflict.
- Cinque aree di navigazione e dettaglio timeline.
- Approvazione con dati congelati, MFA e conferma server.
- Dashboard capitale e budget separati.
- Accessibilità, test widget, integrazione e device.

## 6. Epic P3 — Infrastruttura e adapter

- Valutazione provider UE, contratti, DPA, sub-responsabili e costi.
- Secret manager e rotazione.
- Backup indipendente, cifratura e restore test.
- Monitoring/alert e IDS.
- Adapter marketplace, banca read-only, email, corrieri, AI e object storage.
- Ogni adapter capability-by-capability, disabilitato di default.
- Test sandbox e contratti ufficiali prima dell'attivazione.

## 7. Definition of Done comune

Un ticket è chiuso soltanto quando:
1. requisito e decisione collegati;
2. schema e migrazione revisionati;
3. codice con gestione errori e permessi;
4. test unitari, integrazione e negativi;
5. test concorrenza per denaro/stock/idempotenza;
6. audit e osservabilità;
7. documentazione aggiornata;
8. CI verde sul commit;
9. staging testato quando pertinente;
10. nessuna capability reale abilitata senza gate/consenso.

## 8. Gate complessivi

- **G0 Fondazione:** DB, migrazioni, sicurezza, audit, test CI.
- **G1 Economico:** capitale, budget, richieste, riserve e concorrenza.
- **G2 Workflow:** tutti i bot con flussi simulati e contratti.
- **G3 App:** schermate e stati completi, test device.
- **G4 Sicurezza/UE:** threat model, MFA, secret management, DPA, backup.
- **G5 Simulazione:** 14 giorni consecutivi con dieci bot e nessun effetto reale.
- **G6 Go-live:** report, test e approvazione esplicita Owner.

Il superamento di un gate richiede evidenze registrate. Nessun gate è superato per dichiarazione.
