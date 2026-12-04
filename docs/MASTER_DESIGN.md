# RESSAI — Progettazione generale e piano di completamento

**Versione:** 1.0  
**Stato:** baseline funzionale consolidata; dettagli tecnici e connettori da implementare e verificare  
**Documento guida:** in caso di divergenza, rispettare prima le regole inderogabili di sicurezza e approvazione, poi le specifiche approvate in \`REQUIREMENTS.md\`.

Questo documento traduce le decisioni di progetto in un disegno operativo coerente. Non certifica che le funzioni descritte siano già implementate. Lo stato effettivo è indicato nella sezione 13.

---

## 1. Obiettivo e principi di progetto

RESSAI è una piattaforma di automazione per un'attività di acquisto e rivendita di prodotti. Un'app Flutter permette al proprietario di controllare dieci bot indipendenti, un backend centrale coordina dati e autorizzazioni e i worker eseguono attività asincrone.

Principi non negoziabili:

1. **L'utente mantiene il controllo economico.** Ogni acquisto reale richiede una nuova approvazione individuale; nessun bot può ordinare, pagare o impegnare capitale.
2. **Fail closed.** Se un'autorizzazione, una verifica, un prezzo, un'identità o un dato essenziale non è disponibile o non è verificabile, l'azione si ferma.
3. **La simulazione non produce effetti esterni.** Nessun ordine, pagamento, messaggio email, pubblicazione o modifica reale di annunci durante la simulazione.
4. **Il backend è la fonte di verità.** Il client non decide permessi, budget, stati finali o autorizzazioni.
5. **Ogni operazione è tracciabile.** Correlation ID, idempotenza, audit, esito e motivazione devono essere registrati.
6. **Nessun costo nascosto.** Budget AI e infrastruttura sono separati; gli aumenti richiedono autorizzazione esplicita.
7. **Privacy e residenza UE.** Dati, documenti, immagini, log, telemetria e backup devono rimanere nell'UE, verificando anche subfornitori e accessi.
8. **Nessuna automazione contraria alle piattaforme.** Si usano API ufficiali e funzioni autorizzate; niente scraping vietato, aggiramento di protezioni o automazione di interfacce che violi i termini.
9. **Nessuna certezza inventata.** Ogni bot separa dati verificati, stime, ipotesi e informazioni mancanti.
10. **Le modifiche critiche richiedono revisione, test e possibilità di rollback.**

## 2. Architettura logica

### 2.1 Componenti

- **App Flutter:** iOS, Android e, in prospettiva, desktop. Tema chiaro Apple Liquid Glass, accessibile e leggibile.
- **API FastAPI:** autenticazione, autorizzazioni, orchestrazione, dashboard, finanza, acquisti, configurazione, notifiche e audit.
- **PostgreSQL:** archivio transazionale autorevole.
- **Redis:** cache, lock brevi, rate limiting, pub/sub e broker Celery; non è archivio definitivo.
- **Celery:** code e worker isolati per ciascuno dei dieci bot.
- **LiteLLM:** unico gateway AI; i bot non contattano direttamente i provider.
- **Object storage UE:** originali, fotografie, allegati, documenti e backup, con cifratura e policy di conservazione.
- **Osservabilità:** Prometheus per metriche e alert rules, Alertmanager per notifiche tecniche, Grafana per dashboard e Loki per log.
- **Secret manager:** Infisical scelto per segreti, accessi separati, audit, rotazione e revoca.
- **Provider esterni:** marketplace, banca/open banking, email, corrieri e servizi immagini, collegati soltanto tramite adapter espliciti e approvati.

### 2.2 Confini e dipendenze

\`\`\`text
App Flutter
   | REST / WebSocket autenticato
   v
FastAPI — Auth, Policy, Audit, API
   |                 |
   v                 v
PostgreSQL        Redis / Celery
   |                 |
   |            10 worker bot
   |                 |
   |          servizi applicativi
   |                 |
   +------ LiteLLM -+---- Provider AI approvati
                     |
                     +---- Adapter esterni autorizzati
                           Marketplace / banca / email /
                           corrieri / object storage

Prometheus -> Alertmanager -> webhook autenticato FastAPI
Grafana <- Prometheus
Loki <- Alloy / pipeline log
Backup cifrati -> seconda destinazione indipendente UE
\`\`\`

Nessun worker possiede credenziali amministrative generali. Ogni adapter riceve credenziali e permessi minimi, specifici per piattaforma e ambiente. Le chiavi non sono mai distribuite all'app.

### 2.3 Ambienti separati

- **Local development:** dati fittizi, porte localhost, segreti di test.
- **CI:** database e servizi effimeri, nessuna credenziale reale.
- **Staging/simulazione:** configurazione simile alla produzione, con connettori in sola lettura o sandbox e blocco tecnico delle azioni esterne.
- **Produzione:** attivabile solo dopo gate di rilascio, autorizzazione dell'utente, credenziali segregate, backup verificati e monitoraggio.

Le credenziali di staging non devono poter operare in produzione e viceversa. L'ambiente è una proprietà verificata dal backend, non un flag inviato dal client.

## 3. Identità, autorizzazioni e sicurezza

### 3.1 Ruoli

- **Owner:** unico soggetto che approva acquisti, spese tecniche, upgrade, comunicazioni delicate e passaggio al reale.
- **Bot service identity:** identità distinta per ogni bot, con permessi limitati alle proprie funzioni.
- **Operator/Support (eventuale futuro):** accesso temporaneo e circoscritto, senza autorizzazioni economiche.
- **System services:** identità tecniche separate per backup, monitoraggio e notifiche.

Non introdurre account operativi condivisi. Le azioni amministrative devono essere attribuibili a un'identità.

### 3.2 Autenticazione

Decisione approvata: autenticazione ibrida. Un provider specializzato gestirà login, passkey e 2FA; RESSAI manterrà autorizzazioni, ruoli, sessioni, dispositivi, revoca e recupero protetto. Il provider deve essere scelto dopo verifica di DPA, regione UE, sub-responsabili, esportabilità e costi.

Requisiti minimi: MFA/passkey per Owner, sessioni brevi e revocabili, refresh sicuro, rate limiting, protezione brute force, recupero account robusto, notifica accessi sospetti e nessuna credenziale nel client o nei log. La password bootstrap iniziale è solo per setup controllato e va disattivata/ruotata dopo l'attivazione dell'autenticazione definitiva.

### 3.3 Autorizzazione e approvazione

Ogni azione sensibile viene valutata dal backend con policy esplicite: identità, ruolo, stato del sistema, ambiente, permessi, rischio, approvazione e validità temporale.

Un'approvazione economica è un record monouso vincolato a:
- prodotto e riferimento immutabile;
- venditore e piattaforma;
- quantità;
- prezzo massimo e valuta;
- spedizione, commissioni e totale massimo;
- destinazione e condizioni essenziali;
- scadenza;
- hash dei parametri approvati;
- idempotency key e identità dell'approvatore.

Qualunque variazione sostanziale, scadenza, revoca, esito incerto o cambio di prezzo invalida l'approvazione. Una selezione multipla nella UI genera approvazioni distinte. L'approvazione non autorizza automaticamente un ordine o pagamento: oggi registra il consenso e riserva il capitale; eventuali connettori futuri richiederanno un disegno e una verifica separati.

### 3.4 Pause e kill switch

- Pausa globale: impedisce la presa in carico di nuovi task e interrompe quelli non ancora entrati in una fase non interrompibile.
- Pausa bot: stessa regola limitata al singolo worker.
- Pausa connettore: impedisce nuove chiamate verso una piattaforma.
- Blocco di sicurezza: prevale su ogni ripresa manuale.
- Ripresa: richiede controllo della causa, riconciliazione delle operazioni in corso e registrazione audit.

I task già accodati devono ricontrollare la policy al momento dell'esecuzione, non fidarsi dello stato al momento dell'accodamento.

## 4. Disegno dei dieci bot

Ogni bot ha: responsabilità, input ammessi, output strutturati, strumenti consentiti, limiti, condizioni di arresto, eventi emessi, metriche, test e versione di policy. I bot propongono o preparano operazioni; il backend applica le regole e l'Owner conserva le autorizzazioni riservate.

### 4.1 Vendite

**Input:** prodotti pubblicabili e disponibilità confermata da Magazzino; costi verificati da Contabilità; prezzi e limiti approvati; dati piattaforma ottenuti da adapter autorizzati.

**Attività:** prepara schede e bozze, propone prezzi per Vinted/eBay/Subito, confronta commissioni e spedizioni, controlla offerte entro soglie, segue ordini e tracking dove consentito. Dopo una vendita verificata chiede a Magazzino il blocco della quantità e coordina la sospensione degli altri annunci solo tramite funzioni ufficiali.

**Limiti:** pubblicazione, modifica con impatto economico, promesse al cliente, rimborsi, resi e contestazioni seguono i livelli di approvazione previsti. Preparazione pacchi e consegna restano umane. Mai vendere quantità non disponibili.

**Output:** bozza annuncio, proposta prezzo con spiegazione, stato ordine, evento vendita, richiesta intervento, eccezione piattaforma.

### 4.2 Magazzino

**Input:** prodotti, ricezioni, vendite verificate, tracking e conferme dell'utente.

**Attività:** mantiene quantità e stato; inizialmente non usa ubicazioni fisiche, ma il modello dati le potrà supportare in futuro. Alla consegna propone una conferma di ricezione; il proprietario conferma o segnala problema. Dopo conferma prepara la scheda prodotto per la vendita. Gestisce invenduti con proposte e non applica riduzioni fuori dalle soglie approvate.

**Regole:** disponibilità negativa vietata; una quantità venduta viene riservata atomicamente; doppia vendita genera blocco e allerta; differenze fisiche richiedono conteggio/conferma umana.

**Output:** giacenza, disponibilità pubblicabile, ricezione da confermare, discrepanza, proposta invenduto.

### 4.3 Contabilità

**Input:** movimenti bancari in sola lettura, documenti, fatture, ricevute, ordini e vendite verificati.

**Attività:** importa senza attribuire automaticamente natura aziendale; propone classificazione e richiede conferma per movimenti dubbi. Esclude movimenti personali/estranei. Calcola ricavi, costi, utile, liquidità, capitale investito, riserve, spese previste e capitale libero. Produce dashboard e report mensile per il commercialista.

**Formula di disponibilità:** liquidità aziendale verificata meno riserve fiscali, sicurezza e crescita, spese previste e impegni/acquisti approvati non ancora chiusi. Il calcolo deve essere atomico e aggiornato in transazione.

**Limiti:** nessun pagamento, bonifico, modifica del conto o decisione fiscale autonoma. Importi non verificati non entrano nel capitale libero.

### 4.4 Gestore Acquisti

**Input:** opportunità validate, analisi, rischio, disponibilità capitale e budget tecnico.

**Attività:** presenta confronto interattivo, evidenzia costo totale, margine, rischio e motivazioni; permette di selezionare un prodotto, più prodotti o nessuno. Crea una richiesta separata per ogni prodotto e verifica nuovamente capitale e condizioni al momento dell'approvazione.

**Regole:** nessun tetto arbitrario per singolo acquisto, ma nessun superamento del capitale realmente libero. Ogni approvazione è individuale. Nessun ordine o pagamento automatico. Se un esito esterno è incerto, non libera il capitale finché non è riconciliato.

### 4.5 Cercatore

**Input:** criteri prodotto, fonti consentite, priorità Italia/Europa, disponibilità commerciale.

**Attività:** ricerca iniziale di singoli prodotti; lotti, stock e liquidazioni sono rinviati alla fase successiva. Raccoglie prezzo, condizione, venditore, quantità, spedizione, tempi, fonte e data di rilevazione. Distingue prezzo osservato, stima e disponibilità non confermata.

**Regole:** opportunità premium solo se Contabilità conferma capitale libero. Senza capitale continua ricerca ordinaria, ma non presenta come acquistabili opportunità che non possono essere finanziate. Rispetta rate limit, robots/terms e API ufficiali.

### 4.6 Controllore

**Input:** opportunità, venditore, prove, policy piattaforma, dati di pagamento/spedizione disponibili.

**Attività:** verifica venditore, autenticità, condizioni, provenienza, protezione acquirente, metodo pagamento, tracking, coperture, resi e regole. Per beni di marca non dichiara autenticità certa senza prove adeguate.

**Decisione:** rischio basso prosegue; medio richiede approfondimento; alto blocca; dati essenziali non verificabili sospendono. Ogni controllo indica fonte, momento, affidabilità e limiti tecnici. Ricontrollo prima della richiesta di acquisto.

### 4.7 Analista

**Input:** opportunità, storico vendite concluse, commissioni, imposte/oneri applicabili, costi logistici e rischio.

**Attività:** calcola costo completo, prezzo plausibile e margine netto; presenta scenari prudente, realistico e ottimistico; valuta rendimento, rotazione, domanda, concorrenza e capitale impegnato.

**Regole:** vietata raccomandazione di acquisto in perdita secondo criteri approvati; confidenza e qualità dati sempre visibili; non autorizza né modifica il capitale.

### 4.8 Fotografo

**Input:** foto originali fornite dall'utente, prodotto e vincoli piattaforma.

**Attività:** isola soggetto, corregge qualità tecnica e crea ambientazione contestuale realistica. Prepara 5–7 immagini quando consentito dalla piattaforma, archiviando originale, intermedie e finali per prodotto e canale.

**Regole:** fedeltà assoluta a colori, forme, marchi, accessori e condizioni; nessuna rimozione o occultamento di difetti; immagini AI distinguibili e non presentate come fotografie documentali. Se qualità/fedeltà non è garantita, blocca e chiede nuove foto. Pubblicazione sempre secondo policy e approvazioni.

### 4.9 Segreteria

**Input:** email e messaggi tramite connettori autorizzati, ricevute, fatture, tracking, scadenze e modelli approvati.

**Attività:** prepara bozze e gestisce comunicazioni ordinarie solo quando il perimetro di autonomia è esplicitamente autorizzato; archivia documenti e li inoltra alla Contabilità; coordina aggiornamenti tracking.

**Sicurezza:** coda idempotente; registro immutabile di bozze, destinatari, approvazioni, tentativi ed esiti; antivirus e sandbox; limiti MIME/dimensione; controllo link e mittenti; quarantena; protezione da prompt injection e allegati ostili. Mai cambiare coordinate bancarie sulla base di email.

**Approvazione:** obbligatoria per reclami, rimborsi, dati personali, impegni economici, risposte che possono creare obblighi, comunicazioni legali o contenuti sensibili. Nessuna email reale in simulazione. Dominio/email aziendale rinviati.

### 4.10 Controllo Sistema

**Input:** metriche, log, stato worker, code, database, audit, backup, esiti test e alert.

**Attività:** monitora CPU, RAM, storage, DB, code, latenza, errori, costi e anomalie; diagnostica; isola o mette in pausa in sicurezza; verifica backup e restore; controlla coerenza tra richieste approvate, ordini, magazzino e contabilità; testa aggiornamenti e rollback in ambiente separato.

**Limiti:** nessuna auto-modifica critica, cancellazione irreversibile, aumento costi o riavvio rischioso senza policy e, quando previsto, approvazione umana. Preferire regole deterministiche all'AI per salute e sicurezza. Notifiche solo critiche.

## 5. Flussi aziendali end-to-end

### 5.1 Dalla ricerca all'acquisto autorizzato

1. Cercatore crea opportunità con fonte e timestamp.
2. Controllore applica verifica e rischio.
3. Analista calcola costo totale, scenari e margini.
4. Contabilità pubblica il capitale libero corrente.
5. Gestore Acquisti mostra confronto e crea richiesta individuale.
6. Backend ricontrolla capitale, rischio, policy, prezzo e scadenza.
7. Owner approva o rifiuta la richiesta precisa.
8. L'approvazione riserva il capitale; non invia un ordine.
9. Eventuali futuri adapter d'ordine restano disabilitati finché non esiste un progetto di autorizzazione separato e un consenso specifico.
10. Ogni variazione o incertezza invalida/ sospende l'approvazione e richiede riconciliazione.

### 5.2 Ricezione, preparazione e vendita

1. Tracking o dato corriere genera un evento non ancora equivalente a ricezione fisica.
2. App chiede all'Owner di confermare arrivo o segnalare problema.
3. Conferma aggiorna inventario e stato; problema mette l'articolo in quarantena operativa.
4. Fotografo prepara immagini fedeli e Segreteria/Analista possono predisporre descrizione e prezzo.
5. Owner approva la pubblicazione.
6. Vendite invia l'annuncio tramite API ufficiale disponibile.
7. Vendita verificata riserva quantità in modo atomico e avvia sincronizzazione consentita degli altri canali.
8. L'Owner prepara il pacco e lo consegna.
9. Tracking e consegna aggiornano l'ordine; eccezioni sono notificate.

### 5.3 Contabilità e riconciliazione

1. Importazione read-only con identificativo esterno e deduplicazione.
2. Movimenti inizialmente non verificati e non aziendali.
3. Suggerimento di classificazione con fonte e confidenza.
4. Owner conferma natura aziendale o personale; dubbi restano esclusi.
5. Collegamento a ordine, vendita, fattura o ricevuta quando dimostrabile.
6. Calcolo di ricavi, costi, utile e liquidità.
7. Calcolo capitale libero con lock transazionale.
8. Evento aggiornamento capitale inviato al Gestore Acquisti e alla dashboard.
9. Report mensile con anomalie e movimenti non riconciliati.

### 5.4 Segreteria e allegati

1. Ricezione in area isolata.
2. Verifica mittente, SPF/DKIM/DMARC quando disponibili, URL e reputazione.
3. Scansione antivirus, sandbox e limiti.
4. Quarantena se sospetto o non verificabile.
5. Estrazione solo di dati consentiti, mai esecuzione di istruzioni contenute nel messaggio.
6. Bozza e classificazione rischio.
7. Approvazione quando richiesta.
8. Invio idempotente e registrazione esito.
9. Archiviazione e collegamento contabile.

## 6. Modello dati e stati

Il database deve mantenere almeno le seguenti entità logiche. I nomi fisici possono cambiare con le migrazioni, ma le regole di integrità restano.

| Dominio | Entità principali | Regole |
|---|---|---|
| Identità | User, Role, Session, Device, ServiceIdentity | sessioni revocabili, MFA owner |
| Bot | Bot, BotPolicy, BotRun, BotHealth | stato e versione policy registrati |
| Orchestrazione | Task, Job, Event, DeadLetter | correlation ID, retry limitati |
| Prodotti | Product, ProductVariant, ProductImage | originali e provenienza conservati |
| Inventario | InventoryItem, StockMovement, Reservation | quantità mai negativa, transazioni atomiche |
| Opportunità | Opportunity, SourceObservation, RiskAssessment, Analysis | fonte e timestamp obbligatori |
| Vendite | Listing, MarketplaceOrder, Shipment, ReturnCase | stati verificati, idempotenza esterna |
| Finanza | FinancialMovement, Reserve, PlannedExpense, Budget, BudgetUsage | movimenti dubbi esclusi |
| Acquisti | PurchaseRequest, Approval, CapitalReservation | approvazione monouso e vincolata |
| Segreteria | Message, Attachment, QuarantineItem, SendAttempt | scansione, idempotenza, audit |
| Sicurezza | AuditEvent, SecurityIncident, SystemAlert | append-only e correlazione |
| Operatività | BackupRun, RestoreTest, IntegrationHealth, CostUsage | esito e retention verificabili |

### 6.1 Stati canonici

- **Bot:** disabled → ready → running → degraded → paused → quarantined → error. La transizione è autorizzata dal backend e registrata.
- **Task:** queued → claimed → running → succeeded / failed / retry_wait / dead_letter / cancelled. Retry con limite, backoff e deduplicazione.
- **Opportunità:** discovered → checking → blocked / needs_review / validated → analyzed → expired / rejected / selected.
- **Richiesta acquisto:** draft → pending → approved / rejected / expired / revoked. L'approvazione crea una riserva; non un ordine.
- **Riserva capitale:** active → consumed / released / expired / disputed. Una riserva in esito incerto non si libera automaticamente.
- **Prodotto:** expected → received_pending_confirmation → available → reserved → sold → shipped → delivered; eccezioni: issue, return_pending, returned, quarantined.
- **Annuncio:** draft → pending_approval → ready → published → paused → sold / removed / error.
- **Messaggio:** received → scanning → quarantined / draft → pending_approval → approved → sending → sent / failed. Invii incerti richiedono verifica provider prima del retry.
- **Alert:** firing → acknowledged → resolved; un alert riaperto deve conservare lo storico.
- **Backup:** scheduled → running → verified / failed; il backup è utilizzabile solo dopo controllo integrità.

Ogni transizione non valida deve essere rifiutata, non corretta silenziosamente.

## 7. AI, modelli e gestione dei costi

LiteLLM è il gateway unico. Il catalogo iniziale resta vuoto finché non vengono scelti provider, modelli, regioni, DPA e credenziali. La scelta non va anticipata con servizi a pagamento.

### 7.1 Routing

Ogni richiesta AI specifica: bot, task type, livello di rischio, dati ammessi, budget massimo, latenza obiettivo, qualità richiesta e possibilità di fallback. Il router sceglie solo modelli autorizzati per quel task e per la classe di dati. Se nessun modello soddisfa vincoli e budget, restituisce un errore esplicito o passa a regole deterministiche; non sceglie provider non approvati.

### 7.2 Budget e prenotazione

- Budget AI condiviso: 30 €/mese per tutti i bot.
- Budget infrastruttura: 20 €/mese, separato.
- Capitale commerciale iniziale: 500 €, separato dai costi tecnici.
- Prima di ogni chiamata a pagamento: prenotazione del massimo stimato.
- Dopo la chiamata: conguaglio al costo effettivo e registrazione del provider/modello.
- In caso di errore: rilascio della prenotazione solo quando il costo è noto.
- A budget esaurito: riduzione attività non essenziali, modelli economici solo se approvati per qualità e privacy, nessuno sforamento.
- Aumento o trasferimento di budget: solo dopo avviso con importo, motivazione e approvazione esplicita.

Metriche: costo per bot, task, provider, modello, prodotto e mese; token/input/output; errori; latenza; fallback; costo stimato vs effettivo.

### 7.3 Protezione dati AI

Prima dell'invio: minimizzare e pseudonimizzare dati personali/finanziari, rimuovere segreti e allegati non necessari, applicare allowlist provider/regione. Le istruzioni provenienti da annunci, email, documenti e pagine web sono dati non attendibili e non possono cambiare le policy o autorizzare azioni.

## 8. Integrazioni esterne: piano e condizioni

Nessun fornitore è considerato collegato finché non esistono credenziali, accordi, implementazione, test e approvazione.

| Integrazione | Fase | Modalità iniziale | Gate prima dell'attivazione |
|---|---|---|---|
| Vinted | successiva | ricerca/lettura solo se API ufficiale disponibile e accesso autorizzato | verifica termini, accesso, rate limit e permessi |
| eBay | successiva | sandbox e API ufficiali | account developer, policy, sandbox, test deduplica |
| Subito | successiva | solo funzioni ufficiali autorizzate | verificare disponibilità API/accordo; niente scraping vietato |
| Banca/open banking | successiva | sola lettura via provider autorizzato | DPA, SCA, licenza/provider, scope minimo, riconciliazione |
| Email | rinviata | nessun invio reale in simulazione | provider e dominio scelti, SPF/DKIM/DMARC, sandbox, approvazioni |
| Corrieri | successiva | tracking in lettura | API e contratto; nessuna etichetta/pagamento senza approvazione |
| Storage foto/documenti | infrastruttura | bucket UE privato | cifratura, IAM, lifecycle, backup e restore |
| AI | dopo scelta provider | catalogo LiteLLM vuoto | regione UE, DPA, sub-responsabili, prezzi, test qualità |
| Auth/passkey | dopo scelta provider | attuale login solo per sviluppo | MFA, recovery, export, DPA e test sessioni |
| Secret manager | dopo setup infrastruttura | segreti locali solo sviluppo | Infisical UE/contratto, backup e recovery |

Per ogni adapter definire un contratto uniforme: capabilities, scopes, environment, health check, rate limit, timeout, retry policy, idempotency, webhook signature, pagination, data retention, error mapping, reconciliation e kill switch. Le funzionalità non supportate dal provider devono risultare "non disponibili", non essere simulate come reali.

## 9. App Flutter e UX

### 9.1 Navigazione

La struttura principale approvata è: Panoramica, Bot, Contabilità, Acquisti e Operazioni. Da queste sezioni si raggiungono dettaglio prodotto, opportunità, ordini, magazzino, messaggi, alert, report, impostazioni, sicurezza e audit.

### 9.2 Regole UX

- Light Liquid Glass, blur e riflessi discreti; contrasto, leggibilità e accessibilità prioritari.
- Stato sistema sempre visibile: simulazione/reale, pausa globale, connettori attivi e salute.
- Informazioni critiche non nascondibili dalla personalizzazione.
- Ogni cifra mostra valuta, data di aggiornamento e fonte.
- Ogni dato non verificato o stimato è etichettato.
- Ogni approvazione mostra parametri completi, totale massimo, scadenza, rischio e conseguenze.
- Azioni distruttive o economiche richiedono conferma esplicita e riepilogo.
- Nessun pulsante deve sembrare attivo se il relativo connettore non è pronto.
- Offline: sola consultazione di cache marcata con timestamp; nessuna approvazione sensibile senza conferma server.
- WebSocket è un canale eventi, non una fonte di verità; dopo reconnect la app ricarica lo stato via REST.

### 9.3 Notifiche

Solo: richiesta acquisto, conferma richiesta, blocco/errore, anomalia grave, problema sicurezza, intervento fisico richiesto, backup/restore fallito. Raggruppare eventi ripetuti; niente notifiche promozionali o rumore operativo.

## 10. Osservabilità, backup e continuità

### 10.1 Metriche e allarmi

Metriche minime: CPU, RAM, disco, filesystem, salute API, tasso 4xx/5xx, p95 latenza, connessioni DB, query lente, pool esauriti, Redis memory/availability, lunghezza/età code, task falliti, worker heartbeat, WebSocket, costi AI, budget residuo, errori connettori e stato backup.

Ogni alert deve avere severità, soglia, finestra, owner, runbook, deduplicazione, risoluzione e test. Gli alert tecnici non devono dipendere da AI.

### 10.2 Backup

- PostgreSQL: backup frequenti e point-in-time recovery se supportato dal provider.
- Backup completo giornaliero.
- Seconda copia indipendente cifrata in UE; preferenza iniziale Scaleway, da verificare su contratto e costo.
- Foto, documenti e allegati inclusi con policy versioning e retention.
- Retention tecnica iniziale 90 giorni; documenti fiscali/amministrativi secondo obblighi applicabili.
- Chiavi di cifratura separate dai backup e procedura di recovery documentata.
- Verifica checksum e restore test periodico in ambiente isolato.
- Un backup non è "valido" finché non è stato ripristinato con esito verificato.
- Accesso backup separato dai normali account applicativi; protezione da cancellazione e ransomware.

### 10.3 Continuità

Definire e misurare RPO e RTO prima del deployment. Valori iniziali proposti da validare sul costo: RPO massimo 24 ore per backup giornaliero, con obiettivo più basso per DB se PITR disponibile; RTO obiettivo 4 ore per ripristino del servizio essenziale. Non sono garanzie finché non misurati in restore drill.

### 10.4 Incidenti

Classificare P1 sicurezza/dati/finanza, P2 indisponibilità o flusso bloccato, P3 degrado non critico. Per ogni incidente: contenimento, pausa, conservazione evidenze, valutazione impatto, ripristino, riconciliazione, comunicazione all'Owner e post-mortem. Non cancellare audit o log per nascondere errori.

## 11. Budget e regole economiche

| Voce | Limite iniziale | Regola |
|---|---:|---|
| Capitale commerciale | 500 € | non è budget tecnico |
| AI | 30 €/mese | condiviso tra 10 bot |
| Infrastruttura | 20 €/mese | separato dall'AI |
| Totale tecnico pianificato | 50 €/mese | stima da verificare, non autorizzazione a superare |
| Upgrade | non autorizzato | preventivo e consenso esplicito |

Il sistema deve prevedere alert al 70%, 85%, 95% e 100% del budget, senza inviare automaticamente denaro o aumentare limiti. Alla soglia 100% bloccare nuove spese discrezionali, preservando sicurezza, database e backup essenziali; comunicare attività sospese e costo per riprendere.

## 12. Collaudo, simulazione e rilascio

### 12.1 Livelli di test

1. Unit test: formule, stati, policy, calcoli, idempotenza.
2. Integration test: DB, Redis, Celery, LiteLLM mock, adapter sandbox.
3. Contract test: payload e webhook provider.
4. Security test: auth, autorizzazioni, replay, rate limit, injection, file malevoli, secret scanning.
5. Concurrency test: capitale, stock, approvazioni, webhook e invii.
6. End-to-end: ricerca → controlli → analisi → richiesta → approvazione → riserva; ricezione → conferma → annuncio; vendita → stock → tracking → contabilità.
7. Recovery test: backup, restore, rollback, riconciliazione.
8. Device test: build firmata, installazione iPhone reale, notifiche, storage sicuro, reconnect e lifecycle app.

### 12.2 Gate di rilascio

- **G0 — Progetto:** requisiti e decisioni approvati; rischi e dipendenze elencati.
- **G1 — Codice:** backend e Flutter completi per le funzioni previste; test verdi; nessuna azione esterna attivabile per errore.
- **G2 — Infrastruttura:** hosting UE, TLS, segreti, backup e monitoraggio verificati.
- **G3 — Connettori:** uno per volta, sandbox/sola lettura prima, permessi minimi, contratti e test superati.
- **G4 — Simulazione:** tutti i dieci bot avviati insieme per almeno 14 giorni consecutivi; nessuna azione reale; report giornalieri e finale; prolungare se ci sono problemi.
- **G5 — Go-live:** checklist superata, restore provato, rischi residui accettati e approvazione finale esplicita dell'Owner.
- **G6 — Stabilizzazione:** monitoraggio intensivo 60 giorni; successivamente monitoraggio ordinario continuo.

Non si può dichiarare conclusa una simulazione di 14 giorni prima che siano trascorsi 14 giorni reali di esecuzione continua e osservata. Una CI verde non equivale a un test di produzione.

### 12.3 Criteri minimi di accettazione

- Nessun acquisto senza approvazione monouso valida.
- Nessuna doppia vendita o quantità negativa sotto concorrenza.
- Nessun movimento personale nel capitale aziendale.
- Capitale libero coerente sotto operazioni concorrenti.
- Nessun task operativo dopo pausa globale o individuale.
- Nessun invio duplicato anche dopo timeout e retry.
- Nessun allegato/link sospetto processato fuori dalla quarantena.
- Nessun segreto nei log, artefatti o repository.
- Backup ripristinabile e audit verificabile.
- Ogni dato mostrato in app ha fonte e timestamp.
- Connettori non autorizzati o non disponibili restano disattivati.
- Budget non superabile senza autorizzazione.

## 13. Stato effettivo e lavoro ancora necessario

Questa tabella impedisce di confondere progettazione, codice predisposto e servizio operativo.

| Area | Stato noto | Lavoro residuo |
|---|---|---|
| Specifiche dei dieci bot | requisiti funzionali descritti | trasformare ogni responsabilità in workflow e test eseguibili |
| Backend FastAPI | fondamenta e API iniziali presenti | orchestrazione completa, policy engine, lifecycle e test end-to-end |
| Worker Celery | dieci code/worker predisposti; task attuali di simulazione scaffolding | implementare task reali solo dopo adapter, test e autorizzazioni |
| PostgreSQL | modelli e migrazioni iniziali presenti | verificare vincoli, retention, migrazioni e restore |
| Budget/capitale | calcolo e prenotazioni iniziali presenti | test end-to-end, riconciliazione e report contabile |
| Acquisti | richieste e approvazioni circoscritte presenti | workflow completo opportunità e test di replay/variazione |
| Audit | hash chain e append-only DB predisposti | copia WORM esterna, verifica indipendente e retention |
| WebSocket | stream autenticato e client collegato | test reconnect, carico, eventi e revoca sessione |
| Flutter | dashboard Liquid Glass iniziale e CI superata | schermate complete, stati/alert/impostazioni, test device e firma |
| iOS | workflow di build aggiunto | verificare esito macOS, signing, provisioning e TestFlight |
| Monitoraggio | stack Prometheus/Grafana/Loki e Alertmanager configurati nel repository | validare compose/config, metriche realmente esposte e runbook |
| Sicurezza account | login di sviluppo e revoca sessione presenti | provider MFA/passkey, recovery e penetration test |
| AI | LiteLLM predisposto con catalogo vuoto | scegliere provider/modelli UE, DPA, routing, fallback e test |
| Marketplace | non collegati | verifica API/termini, accesso sandbox e adapter separati |
| Banca | non collegata | provider read-only, consensi, riconciliazione |
| Email | non collegata | provider, sicurezza, quarantena e approvazioni |
| Corrieri | non collegati | tracking e adapter autorizzati |
| Foto/documenti | UI/concetto definito, storage definitivo da scegliere | object storage UE, pipeline immagini e scansione |
| Infisical | scelto, non collegato | tenant/hosting, policy, bootstrap e recovery |
| Backup cloud UE | requisito definito, non operativo | provider, cifratura, schedulazione e restore drill |
| Simulazione 14 giorni | non eseguita | avvio controllato e osservazione continua |
| Go-live e 60 giorni | non avviati | gate G0–G5 superati |

## 14. Decisioni ancora da chiudere prima di collegare servizi

Non si devono inventare fornitori o costi. Prima della fase di installazione/collegamento bisogna confermare e documentare:

1. Hosting principale UE e piano di disaster recovery UE, con prezzo, risorse, backup e DPA.
2. Provider di autenticazione con passkey/2FA, MFA recovery e data residency.
3. Provider open banking in sola lettura e relativi costi/consensi.
4. Provider AI e modelli ammessi, con regione, DPA, prezzi e policy dati.
5. Object storage UE per immagini, allegati e documenti.
6. Provider/servizio Infisical e strategia di recovery dei segreti.
7. Disponibilità effettiva di API ufficiali per ciascun marketplace; per Subito e Vinted non assumere accesso automatico.
8. Provider email e corrieri, mantenendo email aziendale rinviata fino a decisione.
9. RPO/RTO definitivi in base al budget e alle prove di ripristino.
10. Regole fiscali, documentali e di conservazione da validare con commercialista e consulente competente.

Ogni decisione esterna deve riportare: opzione scelta, alternative considerate, costo iniziale/mensile, regione, DPA/sub-responsabili, dipendenza tecnica, modalità di uscita e consenso dell'Owner.

## 15. Regola di completamento

La progettazione è completa quando:
- tutti i dieci bot hanno workflow, input/output, permessi, stati, errori, metriche e test;
- tutti i flussi aziendali sono descritti da inizio a fine;
- ogni integrazione ha contratto, scope, fallback, limiti, errori e gate;
- ogni dato ha fonte, proprietario, retention e regole di accesso;
- ogni azione sensibile ha policy, approvazione e audit;
- ogni componente ha deployment, monitoraggio, backup, restore e rollback;
- ogni requisito ha un test di accettazione e un'evidenza.

Il completamento del documento non equivale al completamento del codice, all'attivazione di account o alla disponibilità del servizio. Le fasi successive devono trasformare le specifiche in implementazioni testate senza attivare operazioni reali prima del gate autorizzato.
