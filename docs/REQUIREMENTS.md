# Specifica funzionale approvata — baseline RESSAI

Questa specifica consolida le decisioni esplicite dell'utente. Descrivere un requisito non significa che sia già implementato. Nessuna integrazione esterna può essere dichiarata operativa finché non è stata realizzata, testata e autorizzata.

## 1. Obiettivo e piattaforme

RESSAI è un sistema di automazione aziendale con dieci bot specializzati, coordinati da un backend centrale e controllabili da un'unica app Flutter per iPhone, Android e computer. I bot devono poter operare H24/7 nel cloud quando il sistema sarà messo in produzione.

- Backend: Python + FastAPI.
- Database centrale: PostgreSQL.
- Code e coordinamento asincrono: Redis + Celery.
- Comunicazione app/backend: REST API per comandi e dati, WebSocket per aggiornamenti in tempo reale.
- Dieci worker indipendenti, uno per ciascun bot, coordinati dal sistema centrale.
- AI modulare multi-modello con LiteLLM come gateway centrale obbligatorio: più provider, selezione per task in base a qualità, complessità e costo, fallback automatico e tracking centralizzato; nessun bot può collegarsi direttamente ai provider.
- Dati personali e finanziari minimizzati prima dell'invio; modelli/provider ammessi solo dopo verifica di regione UE, DPA, sub-responsabili e trasferimenti.
- Client Flutter multipiattaforma.
- Interfaccia: Apple Liquid Glass, tema Light come impostazione iniziale, superfici chiare traslucide, blur morbido, riflessi e bordi discreti, profondità e animazioni fluide; minimalismo e leggibilità prima degli effetti.
- L'utente gestisce inizialmente il progetto da iPhone e non vuole acquistare server o servizi nella fase iniziale di sviluppo.

## 2. Regole generali inderogabili

1. Ogni acquisto reale richiede approvazione umana individuale, anche dopo l'avvio definitivo.
2. I bot non possono effettuare autonomamente pagamenti, ordini o impegni economici.
3. L'approvazione deve identificare precisamente venditore, prodotto, quantità, prezzo massimo, spese, valuta e scadenza. Se cambia un elemento sostanziale, occorre una nuova approvazione.
4. Resi, rimborsi e contestazioni seguono un flusso ibrido: il sistema prepara e gestisce le attività consentite, ma la decisione finale è dell'utente.
5. È disponibile una pausa globale e una pausa individuale dei bot. I blocchi di sicurezza prevalgono su ogni comando operativo.
6. Notifiche mirate agli eventi importanti: acquisti da approvare, errori bloccanti, anomalie gravi e problemi di sicurezza.
7. Le attività automatiche devono essere tracciabili, idempotenti, reversibili quando possibile e limitate da timeout, retry e circuit breaker.
8. Se un controllo è tecnicamente impossibile, il bot deve dichiararlo; non deve fingere di aver verificato.

## 3. I dieci bot e le specifiche

### 3.1 Vendite
- Marketplace iniziali: Vinted, eBay e Subito.
- Gestisce annunci e rivendita multipiattaforma.
- Sincronizzazione annunci automatica: quando un articolo viene venduto, aggiorna il Magazzino e sospende/rimuove gli altri annunci sulle piattaforme dove le API e le regole lo consentono.
- Ordini e spedizioni: gestione automatica di flussi, stato, tracking e avvisi dove le integrazioni ufficiali lo permettono.
- Preparazione fisica del pacco e consegna al corriere restano a carico dell'utente.
- Prezzi adattivi per piattaforma: calcola il prezzo considerando costo d'acquisto, commissioni, spedizione, margine minimo, concorrenza, domanda e velocità di vendita; non scende mai sotto il margine minimo senza autorizzazione.
- Gestione offerte adattiva: accetta, rifiuta o formula controproposte automaticamente solo entro margini, soglie e limiti configurati; fuori limite richiede decisione umana.
- Resi, rimborsi e contestazioni: modalità ibrida con approvazione finale dell'utente.
- Dashboard Vendite semplice e chiara.
- Nessuna automazione deve violare le condizioni d'uso o aggirare limiti tecnici delle piattaforme.

### 3.2 Magazzino
- Gestisce prodotti, disponibilità e stati degli ordini.
- In fase iniziale non sono previste ubicazioni fisiche o scaffalature; il modello deve poterle introdurre in futuro.
- Alla ricezione del pacco, registra automaticamente i dati disponibili e chiede all'utente soltanto la conferma di arrivo.
- L'utente può segnalare un problema con un'azione/pulsante dedicato.
- Dopo la conferma di ricezione, prepara automaticamente l'articolo per la vendita; la pubblicazione dell'annuncio richiede approvazione umana.
- Gestisce automaticamente gli invenduti con valutazioni intelligenti e proposte di intervento; non applica riduzioni di prezzo fuori dalle soglie approvate.
- Gli stati si aggiornano automaticamente sulla base di eventi verificati; la conferma di ricezione e la segnalazione problema restano azioni dell'utente.
- Notifiche soltanto per problemi, anomalie o interventi richiesti.
- Si integra con Vendite per evitare vendite multiple dello stesso articolo e per sincronizzare disponibilità.

### 3.3 Contabilità
- Automazione contabile e calcolo automatico di ricavi, costi, utile, liquidità e capitale investito.
- Fonti previste: collegamento bancario in sola lettura e documenti/fatture/ricevute.
- Nessuna disposizione di pagamento o modifica del conto bancario.
- Riconosce e registra esclusivamente i movimenti relativi a RESSAI; ignora i movimenti personali o estranei.
- I movimenti dubbi o non verificabili non vengono classificati automaticamente e restano esclusi finché non vengono chiariti.
- Dashboard in tempo reale e report mensile.
- Calcola il capitale realmente disponibile sottraendo riserve, spese previste e impegni/acquisti già approvati.
- Gestisce riserve distinte per obblighi fiscali, sicurezza e crescita.
- Produce documentazione e riepiloghi utili per la gestione amministrativa e per il commercialista.
- Comunica al Gestore Acquisti il capitale effettivamente disponibile in tempo reale; il Gestore Acquisti aggiorna automaticamente il proprio budget.
- Non può spostare denaro né usare il capitale commerciale per coprire i costi tecnici senza autorizzazione.

### 3.4 Gestore Acquisti
- Riceve opportunità da Cercatore, Controllore e Analista.
- Verifica in tempo reale il capitale libero comunicato dalla Contabilità, al netto di riserve, spese previste e acquisti già approvati.
- Non applica un limite fisso per singolo acquisto: il solo limite è il capitale effettivamente disponibile, senza superare gli impegni già riservati.
- Presenta una dashboard comparativa interattiva e futuristica, coerente con Liquid Glass.
- L'utente decide personalmente quali prodotti acquistare: può selezionare un prodotto, più prodotti oppure nessuno.
- Ogni singolo acquisto richiede una propria approvazione; approvare una selezione non autorizza automaticamente altri acquisti o variazioni.
- Il bot non invia ordini né pagamenti: l'approvazione è un'autorizzazione circoscritta, non un'autorizzazione generale.
- Aggiorna il budget automaticamente quando la Contabilità comunica variazioni del capitale disponibile.
- Se ordini o pagamenti falliscono, aggiorna lo stato, verifica l'esito prima di liberare il capitale, notifica l'utente e non ritenta senza una nuova approvazione.
- Se il budget AI si esaurisce, riduce le attività e non sfora.

### 3.5 Cercatore
- Priorità geografica: Italia ed Europa.
- Fase iniziale: ricerca di singoli prodotti.
- Lotti, stock all'ingrosso e liquidazioni di magazzino soltanto in una fase successiva, quando il capitale sarà sufficientemente elevato e la situazione finanziaria lo consentirà.
- Ricerca opportunità e raccoglie prezzo, condizioni, venditore, disponibilità, spese, tempi e fonti.
- Segnala offerte eccezionali ed errori di prezzo soltanto quando esiste capitale realmente disponibile; senza capitale libero continua la ricerca ordinaria, senza notifiche prioritarie o proposte d'acquisto.
- Può proporre opportunità premium di qualità superiore e prezzo maggiore soltanto quando la Contabilità conferma capitale realmente libero dopo riserve, spese previste e acquisti approvati.
- Se il capitale libero non è sufficiente, continua la ricerca ordinaria e non presenta opportunità premium come acquistabili.
- Distingue sempre dati verificati, stime e informazioni mancanti.

### 3.6 Controllore
- Verifica venditore, prodotto, autenticità, condizioni, provenienza, annunci, frodi e rischi.
- Per pagamenti e spedizioni controlla, dove i dati e le integrazioni lo consentono: protezione acquirente, modalità e sicurezza del pagamento, affidabilità del venditore, tracking/corriere, copertura per danni o smarrimento, resi/rimborsi e regole della piattaforma.
- Per prodotti di marca/lusso approfondisce autenticità e provenienza senza dichiarare certezze non dimostrabili.
- Rischio basso: può proseguire nel flusso di valutazione.
- Rischio medio: approfondisce e richiede ulteriori riscontri.
- Rischio alto: blocca la proposta.
- Dati essenziali non verificabili: sospende la proposta fino a chiarimento.
- Ricontrolli continui prima dell'invio al Gestore Acquisti e prima dell'acquisto.
- Fornisce riepilogo immediato e rapporto completo delle verifiche.
- Comunica esplicitamente quali verifiche non sono tecnicamente possibili.
- Notifica solo eventi importanti e blocchi rilevanti.

### 3.7 Analista
- Calcola tutti i costi: acquisto, spedizione, commissioni, imposte e oneri applicabili, imballaggio, resi/rimborsi attesi, conversioni valutarie e altri costi pertinenti.
- Stima prezzi sulla base di vendite concluse, annunci attivi, storico, domanda e concorrenza.
- Confronta piattaforme e canali di vendita.
- Calcola ricavo atteso, margine, utile netto, rendimento del capitale e tempo/velocità di rotazione.
- Produce tre scenari: prudente, realistico e ottimistico.
- Applica soglie dinamiche e un blocco inderogabile agli acquisti che risultano in perdita secondo i criteri approvati.
- Classifica opportunità per utile, rendimento, velocità, rischio e capitale necessario.
- Valuta crescita del capitale tenendo conto di utili effettivamente realizzati, rotazione e rischio.
- Indica affidabilità e qualità dei dati, distinguendo fatti e stime.
- Raccomanda, ma non autorizza mai un acquisto.

### 3.8 Fotografo
- Isola il soggetto e migliora la presentazione delle fotografie.
- Stile scelto: ambientazione contestuale realistica ("context").
- Produce 5–7 immagini di qualità elevata e realistica per prodotto, nei limiti richiesti dalla piattaforma.
- Eventuali immagini aggiuntive generate con AI devono essere chiaramente distinte dalle fotografie reali.
- Conserva originali, versioni intermedie e finali, organizzate per prodotto e piattaforma.
- Procede senza approvazione quando tutti i controlli di qualità e fedeltà sono superati; se le foto non sono sufficienti, blocca il lavoro e chiede nuove immagini.
- Apprendimento moderato; notifiche soltanto per problemi o intervento necessario.
- Mantiene fedeli colori, forme, marchi, dettagli e condizioni reali del prodotto.
- Non altera difetti, usura, autenticità o stato dell'articolo e non crea immagini che possano ingannare l'acquirente.
- Prepara immagini e contenuti per gli annunci; pubblicazione e modifica rispettano permessi e regole del marketplace.

### 3.9 Segreteria
- Gestisce email RESSAI, marketplace, fornitori, clienti e corrieri; email ordinarie autonome, comunicazioni delicate con approvazione.
- Gestisce bozze, comunicazioni, ricevute, documenti, tracking, scadenze, archivio e report amministrativi.
- Organizza ricevute e fatture e le trasmette alla Contabilità; coordina tracking con Magazzino e Vendite.
- Rileva phishing, truffe, impersonificazione e contenuti sospetti; blocca azioni insicure.
- Non modifica mai coordinate bancarie sulla base di istruzioni ricevute via email.
- Permessi minimi, protezione elevata, privacy rigorosa, backup/versionamento/conservazione e controllo degli account.
- Notifiche soltanto per problemi importanti o interventi necessari.
- Coda di invio con idempotenza e prevenzione dei duplicati.
- Registro completo e non alterabile di comunicazioni, tentativi, approvazioni ed esiti.
- Scansione antivirus e sandbox degli allegati; limiti di formato e dimensione.
- Verifica link e mittenti; contenuti sospetti in quarantena.
- Approvazione esplicita per comunicazioni delicate, impegni economici, dati personali, reclami e risposte che possono creare obblighi.
- Nessun invio reale durante la simulazione.
- Dominio ed email aziendale sono rinviati; in avvio si privilegiano soluzioni gratuite/economiche.

### 3.10 Controllo Sistema
- Stack di monitoraggio scelto: Grafana, Prometheus e Loki.
- Gestione centralizzata dei segreti scelta: Infisical, con accessi separati, audit, rotazione e revoca; nessun segreto nel codice.
- Monitoraggio H24 e in tempo reale di CPU, RAM, storage, database, code Redis/Celery, errori, blocchi, latenza, prestazioni, consumi e anomalie.
- Diagnosi, correzione e verifica automatiche; se un bot o componente è guasto o a rischio, lo isola o mette in pausa in sicurezza.
- Isolamento o pausa automatica dei componenti sospetti; possibilità di pausa globale e individuale.
- Backup separati e frequenti, verifica integrità, ripristino selettivo e riconciliazione dei dati.
- Sicurezza elevata, rilevamento intrusioni e controllo accessi.
- Controlla coerenza tra approvazioni, pagamenti, ordini, magazzino e contabilità.
- Aggiornamenti testati in ambiente isolato prima del rilascio; rollback alla versione precedente disponibile.
- Modifiche critiche, operazioni rischiose e azioni irreversibili richiedono approvazione umana.
- Modifiche critiche richiedono approvazione umana.
- Simulazioni periodiche di guasto e ripristino.
- Ottimizza i costi e preferisce metriche/regole deterministiche all'uso superfluo di AI.
- Audit completo; notifiche solo critiche.
- Apprendimento e miglioramento continuo senza auto-modifiche critiche non approvate.
- Decisioni rischiose e irreversibili restano all'utente.

## 4. Finanza e limiti di spesa

- Capitale commerciale iniziale: **500 EUR**.
- Budget AI iniziale: **30 EUR/mese**, condiviso tra i dieci bot.
- Budget infrastruttura: **20 EUR/mese**, separato dal budget AI.
- Totale tecnico iniziale pianificato: 50 EUR/mese, da verificare sui costi effettivi dei servizi.
- Ogni aumento richiede avviso preventivo con motivazione e costi e autorizzazione esplicita.
- Il capitale commerciale non copre automaticamente costi AI o infrastruttura. Eventuale uso eccezionale soltanto con consenso esplicito; priorità agli utili netti effettivamente realizzati.
- Il budget AI di 30 €/mese è condiviso tra i dieci bot e può essere redistribuito autonomamente tra categorie AI entro il tetto, senza aumento.
- Esaurito o insufficiente il budget: proteggere sempre sicurezza, database, backup e funzioni essenziali; scegliere alternative AI economiche senza sacrificare sicurezza/qualità essenziale, rallentare o sospendere attività non essenziali; nessuno sforamento automatico.
- Il budget infrastruttura resta separato a 20 €/mese; ogni aumento richiede avviso e autorizzazione.
- La disponibilità commerciale è: liquidità verificata meno riserve fiscali/sicurezza/crescita, spese previste e impegni approvati.
- La Contabilità è la fonte autorevole del capitale libero; il Gestore Acquisti riceve l'aggiornamento in tempo reale.
- Nessun bot può modificare i limiti o spostare fondi.

## 5. Cloud, disponibilità e protezione dati

- Architettura cloud completa H24/7, con dieci worker indipendenti e controllo centrale.
- Se le risorse sono insufficienti, il sistema prima ottimizza e riduce attività non essenziali; soltanto dopo propone un potenziamento con costi e motivazione.
- Nessun upgrade o aumento di spesa senza autorizzazione.
- Dati app, database, foto, documenti, log, telemetria e backup devono rimanere nell'UE.
- Verificare anche DPA, sub-responsabili, accessi di supporto e trasferimenti extra-UE: la sola regione del server non è sufficiente.
- Backup avanzati: copie frequenti del database, backup giornaliero completo, seconda copia indipendente (preferenza Scaleway in UE), cifratura, controlli di integrità e test di ripristino.
- Retention iniziale backup: 90 giorni. Documenti amministrativi e fiscali secondo gli obblighi di legge.
- Segreti fuori dal repository, rotazione e revoca; TLS per traffico esterno; privilegi minimi; autenticazione forte e audit.

## 6. Simulazione, collaudo e rilascio

- Tutti e dieci i bot sono predisposti per partire insieme in simulazione.
- Le integrazioni esterne vengono abilitate progressivamente secondo controlli di sicurezza.
- Simulazione minima di **14 giorni**. Durante questa fase: nessun acquisto, pagamento, ordine, invio email o altra azione reale.
- Se si rilevano problemi, la simulazione viene prolungata.
- Al termine viene generato un rapporto automatico con risultati, errori, anomalie, sicurezza, costi, coerenza dei flussi e test falliti.
- Il passaggio al reale richiede approvazione finale esplicita dell'utente.
- Dopo il go-live: monitoraggio intensivo per **60 giorni**, poi monitoraggio continuo ordinario.
- Gli acquisti restano comunque soggetti ad approvazione individuale anche dopo il go-live.

## 7. Stato di implementazione

La presente specifica è il riferimento funzionale. I moduli, le API, le integrazioni, i controlli, i test e l'infrastruttura sono da considerarsi implementati soltanto quando esistono nel repository, superano test pertinenti e sono stati verificati. Le API attuali non autorizzano ordini o pagamenti reali.


## 8. Dashboard, personalizzazione e autenticazione

- Dashboard scelta: opzione B, interattiva completa. Deve mostrare capitale, utile e andamento, dieci bot e avvisi, magazzino e vendite, acquisti da approvare, grafici interattivi, confronto e selezione delle opportunità e aggiornamenti realtime.
- Personalizzazione scelta: opzione B, controllata. L'utente può mostrare/nascondere pannelli e ripristinare il layout; non può compromettere leggibilità o nascondere informazioni importanti di sicurezza/finanza.
- Autenticazione scelta: opzione C, ibrida. Un servizio specializzato gestisce login, passkey e 2FA; RESSAI mantiene internamente autorizzazioni, permessi, sessioni, dispositivi, revoca accessi sospetti e recupero protetto. I bot possono gestire attività operative consentite ma non approvare acquisti o autorizzare operazioni riservate all'utente.
