# DD-07 — Contabilità, ledger e capitale realmente disponibile

Versione: 0.1
Stato: specifica iniziale
Riferimenti: docs/REQUIREMENTS.md, docs/MASTER_DESIGN.md, DD-02, DD-03, DD-04.

## 1. Obiettivo
Definire il sistema contabile gestionale interno di RESSAI: importazione read-only, classificazione prudente, riconciliazione, calcolo costi/ricavi/liquidità e disponibilità commerciale. Non sostituisce contabilità fiscale ufficiale o consulenza del commercialista.

## 2. Principi
- Collegamenti bancari esclusivamente read-only.
- Nessun bonifico, pagamento, modifica conto o disposizione bancaria.
- RESSAI registra soltanto movimenti attribuibili all'attività.
- Movimenti personali/estranei ignorati; dubbi esclusi dal capitale libero.
- La Contabilità è l'unica fonte autorevole del capitale libero.
- Il capitale commerciale iniziale è 500 EUR.
- AI 30 EUR/mese e infrastruttura 20 EUR/mese sono budget tecnici separati.
- Nessun uso del capitale commerciale per spese tecniche senza consenso esplicito.
- Tutti gli importi sono Decimal e hanno valuta.
- Ogni correzione è tracciata con storno, non cancellazione dello storico.

## 3. Fonti e ingestione
Fonti previste:
1. Open banking read-only tramite provider autorizzato.
2. Estratti conto e documenti caricati dall'Owner.
3. Fatture, ricevute e documenti di acquisto/vendita.
4. Ordini e vendite verificati dai marketplace.
5. Costi di spedizione, commissioni e servizi.

Ogni importazione conserva provider, account pseudonimizzato, external_id, data operazione, data valuta, importo, valuta, descrizione originale protetta, timestamp importazione e hash documento quando presente.

Deduplicazione per provider/account/external_id. Se il provider non fornisce ID stabile, usare fingerprint deterministico e coda revisione per possibili duplicati.

## 4. Classificazione
Stati:
- imported_unreviewed;
- suggested_business;
- confirmed_business;
- confirmed_personal;
- excluded_unrelated;
- needs_review;
- disputed.

L'AI può proporre categoria e collegamento ma non conferma movimenti ambigui. Owner conferma la natura aziendale quando le prove non sono sufficienti. Un movimento personale non entra in ricavi, costi aziendali o capitale disponibile.

Ogni classificazione conserva chi l'ha decisa, data, prova, regola e confidenza. Cambi successivi creano una nuova versione/evento.

## 5. Ledger e categorie
Categorie gestionali minime:
- acquisto merce;
- ricavo vendita;
- commissione marketplace;
- spedizione;
- imballaggio;
- reso/rimborso;
- imposte/oneri stimati;
- servizio tecnico AI;
- infrastruttura;
- altro costo aziendale;
- trasferimento interno non reddituale.

Distinguere cassa, ricavo, costo, utile e capitale investito. Una vendita non equivale automaticamente a utile; un trasferimento tra conti non è ricavo; una riserva non è spesa effettiva.

Ogni movimento può essere allocato a più causali con importi che devono riconciliare il totale. Evitare doppio conteggio tra documento e movimento bancario: uno può essere prova dell'altro, non due costi.

## 6. Calcoli
- Ricavi: vendite concluse riconosciute secondo criterio contabile concordato.
- Costi: costo merce, commissioni, spedizioni, imballaggi, resi e altri costi attribuibili.
- Utile gestionale: ricavi riconosciuti meno costi attribuiti, con indicazione di stime e competenza.
- Liquidità verificata: saldo dei conti aziendali verificati, con data e fonte.
- Capitale investito: valore netto del capitale impiegato in merce/operazioni secondo criteri espliciti.
- Margine per prodotto: ricavo netto attribuibile meno costi completi attribuibili.

Ogni dashboard mostra metodo, periodo, valuta, fonte, timestamp e quota stimata/non riconciliata. Non presentare una stima come saldo bancario.

## 7. Riserve
Categorie separate:
- fiscale;
- sicurezza/emergenze;
- crescita/operatività.

Ogni riserva ha importo, valuta, motivo, data, stato e regola di rilascio. Le percentuali o formule di riserva non vengono inventate: saranno configurate e approvate dall'Owner con supporto del commercialista.

## 8. Spese previste e impegni
Spese previste: importo massimo, valuta, scadenza, categoria, stato, fonte e approvatore. Acquisti approvati generano riserve individuali. Una spesa contabilizzata consuma o riconcilia la riserva nella stessa transazione, evitando doppia sottrazione.

Stati: planned, committed, paid/settled, cancelled, disputed. Un esito incerto non libera capitale.

## 9. Capitale libero
Formula gestionale:

capitale libero =
liquidità aziendale verificata
- riserve attive
- spese previste non già riflesse nel saldo o in riserva
- acquisti approvati non ancora riconciliati
- altri impegni vincolanti documentati.

Il motore deve definire per ogni categoria se è già riflessa nella liquidità o nel ledger per non sottrarre due volte la stessa voce.

Il calcolo, la verifica budget e la creazione/rilascio riserva avvengono in transazione PostgreSQL con lock condiviso. Il Gestore Acquisti riceve un evento aggiornamento capitale e deve comunque richiedere un nuovo calcolo al momento dell'approvazione.

Se i dati sono vecchi, incompleti o incoerenti, capitale libero è marcato non verificato e le nuove approvazioni sono bloccate.

## 10. Report
Dashboard live: liquidità, capitale investito, capitale libero, riserve, spese previste, acquisti approvati, ricavi, costi, utile, margine e movimenti da chiarire.

Report mensile: riepilogo per categoria, prodotto, piattaforma, movimenti non riconciliati, documenti mancanti, resi, commissioni, scostamento budget AI/infrastruttura e note per commercialista.

Export: CSV e PDF con periodo, data generazione, valuta, fonti, stime e disclaimer gestionale.

## 11. Controlli e anomalie
- Duplicati o importi incoerenti -> quarantena.
- Movimento personale -> escluso.
- Documento senza movimento -> non contabilizzare come pagato; tenere stato documento.
- Movimento senza documento -> richiedere prova se necessaria.
- Saldo provider non aggiornato -> indicare data e bloccare approvazioni se oltre soglia.
- Differenza tra saldo importato e ledger -> incidente di riconciliazione.
- Spesa tecnica oltre budget -> blocco e richiesta autorizzazione.
- Nessun trasferimento o pagamento automatico.

## 12. Test e criteri di accettazione
- Import ripetuto non duplica movimento.
- Movimenti dubbi non incrementano capitale.
- Trasferimenti interni non generano ricavi.
- Riserva e spesa contabilizzata non sono sottratte due volte.
- Capitale libero è coerente sotto richieste concorrenti.
- Un dato bancario obsoleto è segnalato.
- Una classificazione è ricostruibile e reversibile tramite nuovo evento.
- Budget tecnico non usa capitale commerciale automaticamente.
- Ogni importo ha valuta e fonte.
- Report riconcilia i totali con i movimenti sottostanti.

## 13. Decisioni aperte
Provider open banking, criterio gestionale/contabile da validare con commercialista, regole fiscali applicabili, percentuali riserve, formati import, valute e cambi, retention documenti e periodicità sincronizzazione.
