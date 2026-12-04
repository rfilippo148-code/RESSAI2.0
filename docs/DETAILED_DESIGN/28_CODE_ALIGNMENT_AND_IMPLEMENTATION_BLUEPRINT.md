# DD-28 — Allineamento tra specifiche, API e codice esistente

Versione: 0.1  
Stato: revisione statica del repository; test runtime non eseguiti in questa revisione  
Riferimenti: DD-02…DD-08, DD-24…DD-27.

## 1. Scopo

Questo documento impedisce di confondere i percorsi API proposti con quelli realmente presenti. Registra le differenze osservate nel codice e definisce il prossimo intervento senza introdurre modifiche incompatibili.

## 2. Superficie API osservata

Le route sono state individuate in `backend/app/api.py`; il prefisso effettivo va verificato nell'applicazione FastAPI e nel deployment.

| Area | Route osservate | Note |
|---|---|---|
| Autenticazione | POST /auth/login; GET /auth/me; POST /auth/logout | MFA/passkey non risultano dimostrate dalle route esaminate |
| Bot | GET /bots; PUT /bots/{bot_code}/enabled | La route di abilitazione non equivale ad avvio di workflow |
| Budget | GET /budgets; GET /budgets/usage-by-bot | Limiti e consumo hanno una base backend |
| Acquisti | POST/GET /purchase-requests; POST approve/reject | La richiesta ha idempotency key e scadenza; approvazione da irrobustire secondo DD-26 |
| Contabilità | GET /finance/capital; GET/POST /finance/transactions; POST verify | Le fonti bancarie reali non sono dimostrate |
| Riserve e spese | GET/PUT /finance/reserves/{category}; GET/POST /finance/planned-expenses | Verificare audit, autorizzazioni e concorrenza per ogni mutazione |
| Avvisi | POST webhook Alertmanager; GET /system/alerts; POST acknowledge | Verificare autenticazione/firma del webhook e protezione rete |
| Eventi | WebSocket /ws | Contratto envelope e recupero eventi da completare |
| Metriche | endpoint Prometheus da verificare | Non esporre pubblicamente |

## 3. Modelli ORM osservati

In `backend/app/models.py` sono presenti almeno:
- User, Bot;
- Budget, FinanceSettings;
- FinancialTransaction, FinancialReserve, PlannedExpense;
- PurchaseApproval;
- AuditEvent;
- BudgetUsage, BudgetReservation;
- SystemAlert.

I domini completi del DD-03 (opportunità, prove venditore, analisi, prodotti, immagini, stock ledger, annunci, ordini, spedizioni, messaggi, quarantena, outbox/inbox, task persistenti, identità di servizio) non sono tutti dimostrati dai modelli esaminati. Prima di dichiararli implementati, mappare ogni tabella e migrazione.

## 4. Contratti già presenti e limiti

### 4.1 Richiesta acquisto
Il modello Pydantic osservato richiede descrizione, venditore, riferimento prodotto, quantità, importo EUR e idempotency key; rifiuta campi extra. La creazione assegna scadenza di 24 ore e usa una chiave univoca.

Limiti residui da affrontare:
- la richiesta non congela ancora tutte le prove/versioni richieste da DD-26;
- non è stato dimostrato un hash canonico dei parametri approvati;
- non è stato dimostrato il controllo MFA recente nell'endpoint approve;
- non è stato dimostrato un expected_version/ETag nell'endpoint approve;
- l'approvazione deve avere una chiara scadenza del consenso e una riserva esplicita riconciliabile;
- la risposta deve chiarire che nessun ordine o pagamento è stato eseguito.

Il lock advisory sul capitale è una protezione utile già presente nell'endpoint approve. Non sostituisce gli altri controlli.

### 4.2 Capitale
Il calcolo esistente considera capitale iniziale, movimenti verificati, riserve, spese previste e acquisti approvati. I test mostrano che movimenti personali e non verificati vengono esclusi.

Da validare:
- doppio conteggio quando una spesa approvata diventa un movimento effettivo;
- transazione atomica tra approvazione e riserva;
- trattamento degli esiti incerti;
- riconciliazione importi importati e storni;
- concorrenza tra approvazioni e modifiche a riserve/spese.

### 4.3 Budget AI e infrastruttura
Il modulo budget include prenotazione, consumo, rilascio, settlement e idempotenza; il lock sulla riga Budget protegge l'aggiornamento. AIManager seleziona un profilo, prenota il costo massimo e riconcilia il consumo.

Da completare/verificare:
- distinzione tecnica tra limite hard e richiesta di aumento;
- costo incerto del provider dopo timeout;
- reset del periodo e timezone;
- concorrenza di prenotazioni e settlement;
- evidenza della regione effettiva di trattamento dati;
- costi infrastruttura derivati da fatture/telemetria e non soltanto configurazione manuale;
- nessuna modifica automatica dei tetti 30 EUR AI e 20 EUR infrastruttura.

### 4.4 Worker
I dieci task Celery osservati rifiutano `simulation=False` e restituiscono `simulation_scaffold_only`. Questo è un blocco positivo per la fase attuale, ma non costituisce ancora la simulazione integrata dei processi descritta nel DD-23.

Non rimuovere il blocco finché:
- i workflow non sono implementati;
- gli adapter reali non hanno capability, kill switch e permessi;
- i test negativi provano che task già in coda vengono fermati;
- l'Owner non ha approvato il gate finale.

## 5. Ordine di intervento sul codice

### Fase A — Hardening economico e autorizzazioni
1. Definire sessione Owner e MFA/passkey con provider ancora da scegliere.
2. Aggiungere versionamento e hash canonico della richiesta d'acquisto.
3. Congelare i parametri e le prove, invalidando il consenso quando cambia un dato materiale.
4. Implementare una riserva capitale esplicita con stati active/consumed/released/disputed.
5. Rendere atomici capitale, approvazione, riserva e audit.
6. Aggiungere test concorrenti e test replay.
7. Non introdurre ordine/pagamento.

### Fase B — Fondazione workflow
1. Tabelle per opportunità, osservazioni, venditori, prove, valutazioni e analisi.
2. Tabelle per prodotti, varianti, immagini, movimenti stock e riserve stock.
3. Outbox/inbox transazionale e schema eventi versionato.
4. Task persistenti, lease, retry, dead-letter e correlation ID.
5. Kill switch globale/per bot verificato dal worker immediatamente prima di ogni effetto.

### Fase C — Operazioni commerciali senza provider
1. Cercatore con dataset simulato e normalizzazione.
2. Controllore con checklist verificabile e stati unverified.
3. Analista con calcoli Decimal e scenari.
4. Gestore Acquisti con confronto e approvazioni simulate.
5. Magazzino con ricezione confermata e ledger.
6. Fotografo con pipeline immagini e originali immutabili.
7. Vendite con annunci simulati e sincronizzazione fittizia.
8. Segreteria con messaggi fittizi, scansione mock e quarantena.
9. Contabilità con riconciliazione e report.
10. Controllo Sistema con alert, runbook e test recovery.

### Fase D — App Flutter
1. Contratti typed per ogni endpoint e schema evento.
2. Stati loading/empty/stale/offline/error e retry esplicito.
3. Approvazioni con riepilogo completo e hash/versione mostrati.
4. Dashboard costi AI/infrastruttura separati.
5. Notifiche e audit timeline.
6. Test widget, integrazione e dispositivi reali.

### Fase E — Servizi esterni
Soltanto dopo verifica di API ufficiali, condizioni d'uso, costi, DPA, regione UE, scope e piano di uscita. Ogni adapter resta disabilitato finché non è autorizzato. Non richiedere ora account o credenziali.

## 6. Regole per i prossimi commit

- Ogni modifica schema ha migrazione Alembic e test upgrade da DB vuoto e versione precedente.
- Ogni route mutativa ha schema Pydantic con `extra="forbid"`, autorizzazione server-side, audit, idempotenza e test negativi.
- Ogni worker rilegge policy, stato bot, kill switch e capability prima di agire.
- Ogni funzione monetaria usa Decimal e valuta esplicita.
- Ogni operazione esterna ha stato uncertain e riconciliazione.
- Nessun segreto, provider reale o spesa viene introdotto per comodità.
- Ogni commit aggiorna docs/DEVELOPMENT.md e la matrice DD-24 quando cambia lo stato di un requisito.

## 7. Definition of Done

Un gap si chiude soltanto quando codice, migrazione, test automatici, documentazione e prova CI sono tutti presenti. "File creato" o "endpoint esistente" non sono criteri sufficienti.
