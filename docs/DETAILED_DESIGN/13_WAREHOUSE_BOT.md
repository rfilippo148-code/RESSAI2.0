# DD-13 — Bot Magazzino

Versione: 0.1
Stato: specifica iniziale
Riferimenti: docs/REQUIREMENTS.md sezione 3.2, DD-03, DD-05, DD-14.

## 1. Missione
Gestire inventario, disponibilità e stati fisici degli articoli, coordinandosi con Vendite per impedire vendite multiple. Nella fase iniziale non sono previste ubicazioni fisiche; il modello potrà supportarle in futuro.

## 2. Principi
- Il tracking non prova da solo la ricezione fisica.
- La ricezione richiede conferma Owner oppure segnalazione problema.
- Quantità disponibile mai negativa.
- Prenotazioni e scarichi sono atomici.
- Ogni movimento è tracciato e compensato, non cancellato.
- Nessuna pubblicazione annuncio senza approvazione Owner.
- Notifiche solo per problemi o interventi necessari.

## 3. Scheda prodotto
Campi: product_id, variante, condizione, quantità posseduta, quantità disponibile, quantità riservata, stato, costo attribuito, data acquisto, provenienza, immagini, documenti, canali vendita, note e fonte. Campi non verificati restano marcati.

## 4. Flusso ricezione
1. Evento tracking indica consegna/ritiro.
2. Magazzino crea receiving_confirmation pending.
3. App chiede all'Owner "Ricevuto" o "Segnala un problema".
4. Conferma aggiorna lo stato a received/available dopo controlli.
5. Segnalazione mette prodotto in issue/quarantined e blocca pubblicazione.
6. Dopo conferma, prepara dati per Fotografo e bozza annuncio.
7. La pubblicazione resta in pending_approval.

## 5. Movimenti inventario
Tipi: purchase_expected, receipt_confirmed, reservation, sale_confirmed, shipment_dispatched, return_received, adjustment, damaged, lost, reservation_release. Ogni movimento include quantità, causale, riferimento evento, actor, timestamp e correlation_id.

Le rettifiche richiedono motivo e conferma umana quando impattano quantità fisica. Il saldo deriva dai movimenti e dalle riserve attive.

## 6. Vendita multipiattaforma
Quando Vendite riceve un ordine verificato:
- controlla disponibilità;
- riserva quantità in transazione;
- verifica eventuali ordini concorrenti;
- se la quantità non basta, blocca e segnala conflitto;
- emette evento inventory.reserved;
- richiede sospensione degli altri annunci solo tramite capability ufficiali.

Gli eventi marketplace duplicati sono deduplicati. Un ordine incerto non scarica definitivamente inventario finché non riconciliato.

## 7. Invenduti
Il sistema può individuare articoli fermi e preparare proposte (migliori foto, descrizione, canale o prezzo). Non riduce prezzi fuori soglie approvate e non modifica annunci senza autorizzazione.

## 8. Ubicazioni future
Il modello prevede in futuro location_id, bin/shelf e stock_location, ma tali funzioni restano disattivate nella prima fase. Non mostrare all'utente ubicazioni inesistenti.

## 9. Metriche
Giacenze, quantità riservate, discrepanze, tempo ricezione->conferma, vendite concorrenti bloccate, articoli invenduti, errori sincronizzazione e accuratezza inventario.

## 10. Test e criteri
- Tracking delivered non segna ricevuto senza Owner.
- Segnalazione problema blocca pubblicazione.
- Due vendite concorrenti non vendono lo stesso pezzo.
- Quantità disponibile mai negativa.
- Evento duplicato non duplica movimento.
- Storno conserva storico.
- Pubblicazione richiede approvazione.
- Ubicazioni fisiche non sono attive nella fase iniziale.

## 11. Decisioni aperte
Gestione prodotti multi-quantità, unità di misura, categorie, soglia invenduto e regole di rettifica inventario.
