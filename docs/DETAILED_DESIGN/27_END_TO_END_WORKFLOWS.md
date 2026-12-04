# DD-27 — Workflow end-to-end e passaggi tra i dieci bot

Versione: 0.1  
Stato: specifica funzionale integrata iniziale  
Riferimenti: docs/REQUIREMENTS.md, DD-01…DD-26.

## 1. Obiettivo

Descrivere il ciclo operativo completo di RESSAI, dalla ricerca di un prodotto fino alla vendita, alla riconciliazione contabile e al report. Il flusso è progettato per essere prima simulato. La presenza di una fase nel documento non significa che sia implementata.

## 2. Attori e responsabilità

| Attore | Responsabilità | Non può |
|---|---|---|
| Cercatore | Scoprire e documentare opportunità da fonti consentite | Acquistare o contattare venditori con impegni |
| Controllore | Verificare venditore, articolo, protezioni e rischio | Certificare autenticità senza prove sufficienti |
| Analista | Stimare costi, ricavi, margini, ROI e rotazione | Autorizzare l'acquisto |
| Contabilità | Calcolare capitale libero e registrare movimenti aziendali verificati | Disporre pagamenti o classificare dubbi come certi |
| Gestore Acquisti | Organizzare confronto e richieste individuali | Eseguire ordini o pagamenti |
| Owner | Decidere e approvare ogni acquisto; confermare ricezione e azioni riservate | — |
| Magazzino | Tenere stato e disponibilità degli articoli | Dichiarare ricevuto un pacco senza conferma |
| Fotografo | Preparare immagini fedeli e contenuti visuali | Alterare difetti o condizioni |
| Vendite | Preparare annunci, gestire le capability consentite e gli stati di vendita | Pubblicare o assumere impegni fuori dalle autorizzazioni |
| Segreteria | Gestire documenti e comunicazioni secondo policy | Inviare comunicazioni delicate senza approvazione |
| Controllo Sistema | Monitorare, isolare, avvisare e verificare recovery | Aumentare costi o cambiare policy senza consenso |

## 3. Workflow A — Scoperta e valutazione

1. Il Cercatore interroga soltanto fonti autorizzate e conserva URL, data/ora, prezzo, valuta, disponibilità e identità del venditore disponibili.
2. Il normalizzatore identifica prodotto, marca/modello, variante, condizione e quantità. Non fonde articoli differenti solo perché simili.
3. Il deduplicatore collega osservazioni alla stessa opportunità mantenendo ogni osservazione storica.
4. Il Controllore esegue verifiche possibili e registra prova, fonte, timestamp, esito e limiti. Se un controllo non è eseguibile, lo dichiara.
5. Il Controllore assegna:
   - rischio basso: può passare all'analisi;
   - rischio medio: resta in approfondimento;
   - rischio alto: bloccato;
   - verifica essenziale non disponibile: sospeso/non verificato.
6. L'Analista calcola costo completo e tre scenari; distingue vendite concluse da annunci attivi e stime da fatti.
7. La Contabilità fornisce il capitale libero verificato con timestamp e dettaglio delle riserve.
8. Il Gestore Acquisti mostra solo le opportunità acquistabili nella sezione principale; le altre restano visibili con motivazione e blocco.
9. Il sistema ripete i controlli di freschezza prima della creazione della richiesta.

**Esiti:** eligible, needs_review, blocked, expired. Nessun esito equivale ad acquisto.

## 4. Workflow B — Selezione e approvazione individuale

1. L'Owner confronta le opportunità e seleziona uno o più articoli.
2. Il backend crea una richiesta separata per ogni articolo; nessuna approvazione cumulativa.
3. Ogni richiesta congela venditore, fonte, articolo/variante, condizione, quantità, prezzo, spese, valuta, totale massimo, scadenza, prove e hash.
4. L'app mostra importo massimo, capitale libero prima/dopo, rischio, scenario prudente, data ultima verifica e informazioni mancanti.
5. L'Owner approva o rifiuta la singola richiesta con sessione forte/MFA.
6. Il backend verifica nuovamente:
   - identità e ruolo Owner;
   - MFA recente;
   - chiave idempotenza e versione attesa;
   - integrità hash;
   - prezzo e disponibilità, quando verificabili;
   - esito Controllore e Analista ancora valido;
   - freschezza del capitale;
   - assenza di pause o blocchi;
   - capitale sufficiente sotto lock transazionale.
7. Se tutto è valido, registra approvazione e riserva contabile atomiche.
8. L'app mostra chiaramente: **approvazione registrata; ordine e pagamento non effettuati**.

Ogni variazione sostanziale invalida la richiesta. L'Owner deve esaminare una nuova versione. Un timeout non genera un ordine né un retry.

## 5. Workflow C — Acquisto esterno futuro (fuori dal perimetro attuale)

Il progetto attuale non prevede ordini o pagamenti automatici. Un eventuale futuro acquisto automatizzato richiederebbe un progetto separato, capability per singola piattaforma, verifica contrattuale, sandbox, autorizzazione esplicita, limiti tecnici, gestione degli esiti incerti e approvazione dell'Owner. L'approvazione descritta nel Workflow B non costituisce consenso a introdurre questa funzione.

## 6. Workflow D — Ricezione e inventario

1. Se in futuro un ordine è stato effettuato fuori dal sistema, il Magazzino può ricevere tracking e data stimata solo da fonte attendibile.
2. Lo stato tracking "consegnato" produce `received_pending_confirmation`, non disponibilità.
3. L'Owner conferma l'arrivo fisico oppure segnala problema.
4. In caso di problema, articolo in quarantena; il sistema conserva foto/prove e crea attività di verifica.
5. Dopo conferma, il Magazzino registra evento di ricezione e rende l'articolo disponibile.
6. Ogni movimento è append-only e riferito a prodotto, quantità, motivo e origine.
7. Una vendita prenota atomicamente la giacenza; disponibilità negativa vietata.

## 7. Workflow E — Preparazione annuncio

1. Il Fotografo riceve immagini originali e identificativo prodotto.
2. Verifica qualità minima, leggibilità, fedeltà e presenza di difetti visibili.
3. Conserva originali immutati; produce versioni derivate con collegamento alla versione sorgente.
4. Le immagini AI aggiuntive sono distinte e non sostituiscono prove documentali.
5. Il bot Vendite compone titolo, descrizione, categoria, prezzo e condizioni per la piattaforma.
6. Il prezzo è calcolato considerando costo totale, commissioni, spedizione, margine minimo e soglie approvate.
7. Prima della pubblicazione, l'app presenta annuncio e immagini all'Owner per approvazione.
8. L'eventuale pubblicazione è abilitata soltanto quando adapter e capability sono ufficialmente disponibili, conformi e autorizzati.

## 8. Workflow F — Vendita e sincronizzazione

1. Gli eventi di vendita devono provenire da API/webhook ufficiali o da verifica esplicita.
2. Il sistema deduplica l'evento usando ID esterno e idempotency key.
3. Il Magazzino prenota/scala la quantità in transazione.
4. Gli altri annunci vengono sospesi o aggiornati soltanto dove le API e i termini lo consentono.
5. Se la sincronizzazione fallisce, l'articolo passa a stato di rischio oversell e il sistema avvisa l'Owner; non dichiara completata la rimozione.
6. Il prezzo adattivo resta entro i limiti approvati; sotto il margine minimo serve una nuova decisione umana.
7. La preparazione fisica e consegna al corriere restano azioni dell'Owner.
8. Tracking e stato ordine vengono aggiornati solo da fonte verificata.

## 9. Workflow G — Contabilità e documenti

1. La Segreteria raccoglie ricevute, fatture e comunicazioni; gli allegati passano da antivirus/sandbox e quarantena.
2. Documenti e movimenti sono collegati con riferimenti esterni e fingerprint per prevenire duplicati.
3. La Contabilità propone classificazione; i movimenti dubbi o personali non entrano nel capitale libero.
4. L'Owner chiarisce le classificazioni ambigue.
5. Ricavi, costi, commissioni, spedizione, resi e imposte stimate vengono collegati al prodotto/operazione quando possibile.
6. Il ledger mantiene storicità; correzioni mediante storno e nuovo evento.
7. Il capitale libero viene ricalcolato senza doppio conteggio di riserve, spese e acquisti.
8. Il report mensile evidenzia dati riconciliati, stime, differenze e documenti mancanti.

## 10. Workflow H — Comunicazioni e resi

1. La Segreteria classifica mittente, destinatario, contenuto, sensibilità e rischio.
2. Mittenti/link/allegati sospetti sono messi in quarantena; il contenuto esterno è trattato come dato non attendibile.
3. Le comunicazioni ordinarie possono essere predisposte secondo policy e capability abilitate.
4. Reclami, resi, rimborsi, impegni economici, dati personali e risposte potenzialmente vincolanti richiedono approvazione esplicita.
5. La coda di invio usa chiave idempotenza e registro append-only.
6. In caso di esito incerto, non reinvia automaticamente; riconcilia con il provider o chiede intervento.
7. Nessun pagamento o modifica coordinate bancarie può essere disposto sulla base di una email.

## 11. Workflow I — Monitoraggio e gestione incidenti

1. Controllo Sistema raccoglie metriche da API, DB, Redis, worker, AI gateway, storage e adapter.
2. Regole deterministiche rilevano errori, saturazione, anomalie di budget, task bloccati, divergenze tra stock e vendite e problemi backup.
3. Classifica incidente P1/P2/P3 secondo impatto e rischio.
4. Può mettere in pausa un bot o componente secondo runbook preapprovato.
5. Kill switch globale prevale su ogni task in coda e viene verificato prima dell'effetto esterno.
6. Non può aumentare dimensionamento o spesa, cambiare policy economiche o correggere silenziosamente il ledger.
7. Ogni incidente produce audit, notifica proporzionata, causa, azioni, esito e postmortem.
8. Ripresa solo dopo verifica salute e rimozione del blocco; incidenti P1 richiedono consenso Owner quando previsto dal runbook.

## 12. Workflow J — Simulazione e rilascio

- Tutti i dieci bot entrano insieme nella simulazione minima di 14 giorni.
- Le fonti esterne, se usate, sono read-only o sandbox e autorizzate.
- Ordini, pagamenti, pubblicazioni e invii email reali sono bloccati a livello adapter.
- Ogni workflow genera eventi sintetici e risultati attesi confrontabili.
- Il report deve contenere copertura, errori, duplicati, esiti incerti, costi, capitale simulato, anomalie, recovery e azioni manuali richieste.
- I gate G0-G6 di DD-23 devono essere superati con evidenze.
- Go-live solo dopo approvazione finale esplicita dell'Owner.
- Monitoraggio intensivo per 60 giorni; un incidente grave può comportare pausa e ritorno a simulazione.

## 13. Regole trasversali

1. Nessuna decisione AI sostituisce autorizzazione deterministica.
2. Ogni passaggio tra bot usa schema tipizzato, versione, correlation_id, source evidence e idempotency key quando produce scritture.
3. Dati mancanti, scaduti o incoerenti non sono completati inventando valori.
4. Nessuna azione esterna è considerata riuscita senza conferma verificabile.
5. WebSocket informa; REST/database resta fonte autorevole.
6. Ogni stato e transizione deve essere auditabile.
7. La pausa globale e i blocchi di sicurezza prevalgono su ogni automazione.
8. I costi AI e infrastruttura restano separati dal capitale commerciale e dentro i tetti approvati.

## 14. Test end-to-end obbligatori

- Opportunità con fonte scaduta non arriva alla richiesta approvabile.
- Rischio alto blocca il flusso anche se l'Analista stima un utile elevato.
- Se capitale è non verificato, nessuna richiesta diventa approvabile.
- Due approvazioni concorrenti non superano il capitale disponibile.
- Variazione venditore/prezzo/quantità invalida l'approvazione.
- Doppio webhook di vendita non scala due volte il magazzino.
- Due vendite simultanee dell'ultimo articolo non producono stock negativo.
- Tracking consegnato senza conferma Owner non rende l'articolo disponibile.
- Immagini derivate non alterano gli originali.
- Email sospetta/allegato infetto non raggiunge la coda invio.
- Timeout di invio o adapter non provoca retry cieco.
- Kill switch blocca anche un task già accodato.
- Simulazione non produce effetti esterni reali.
- Report contabile riconcilia movimenti, documenti e operazioni senza doppio conteggio.

## 15. Decisioni aperte

Le soglie economiche, TTL per fonti e offerte, provider, capability marketplace, open banking, email, corrieri, storage, canali di notifica, regole fiscali e retention restano nel registro DD-25. Nessun valore mancante viene inventato in questo workflow.
