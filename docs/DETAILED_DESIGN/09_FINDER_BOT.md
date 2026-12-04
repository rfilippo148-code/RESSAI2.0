# DD-09 — Bot Cercatore

Versione: 0.1
Stato: specifica funzionale/tecnica iniziale
Riferimenti: docs/REQUIREMENTS.md sezione 3.5, DD-03, DD-05, DD-08.

## 1. Missione
Individuare prodotti singoli rivendibili con opportunità di margine, dando priorità a Italia ed Europa. Lotti, stock all'ingrosso e liquidazioni sono rinviati a una fase successiva e richiedono capitale sufficiente e decisione esplicita.

## 2. Confini
Il Cercatore trova e registra opportunità. Non autentica in modo definitivo, non autorizza acquisti, non contatta venditori per impegni, non ordina e non paga. Non usa scraping vietato, account personali non autorizzati, bypass CAPTCHA o elusione rate limit.

## 3. Fonti e priorità
Fonti ammesse soltanto dopo verifica tecnica, contrattuale e delle condizioni d'uso. Priorità:
1. Italia;
2. Unione Europea;
3. Europa extra-UE soltanto quando costi, dogana, IVA, resi e trasferimenti sono valutabili.
Ogni fonte ha capability: search, read details, price observation, availability, seller profile. Capability non disponibili sono dichiarate tali.

## 4. Flusso
1. Riceve categorie/criteri di ricerca configurati.
2. Verifica stato fonte, rate limit, budget e modalità.
3. Interroga la fonte consentita.
4. Normalizza titolo, brand, modello, variante, condizione, prezzo, valuta, spedizione, venditore, quantità e URL.
5. Registra osservazione immutabile con timestamp.
6. Deduplica rispetto a prodotto/opportunità già noti.
7. Applica filtri di esclusione e qualità.
8. Invia opportunità al Controllore.
9. Aggiorna l'osservazione quando il prezzo o la disponibilità cambia.
10. Marca scaduta quando non più verificabile o oltre TTL configurato.

## 5. Dati obbligatori
Fonte e timestamp, URL/riferimento, piattaforma, venditore, titolo originale, prodotto normalizzato, condizione, variante, prezzo, valuta, spedizione se nota, disponibilità e confidenza. Ogni campo deve essere marcato verified, estimated, missing o stale.

## 6. Filtri e deduplica
- Escludere prodotti vietati o non gestibili legalmente.
- Escludere inserzioni duplicate o sospette dalla classifica primaria.
- Non deduplicare varianti diverse come identiche.
- Usare identificatori EAN/GTIN/modello solo quando verificati.
- Fingerprint secondario su brand/modello/variante/condizione e fonte.
- Conservare più osservazioni storiche, non sovrascrivere prezzo precedente.
- URL o dati non raggiungibili non sono considerati disponibilità attuale.

## 7. Opportunità premium
Il Cercatore può continuare ricerca ordinaria anche con capitale insufficiente. Le offerte eccezionali/premium sono promosse a priorità soltanto se Contabilità restituisce capitale libero verificato, aggiornato e sufficiente. In caso contrario possono essere conservate come osservazioni non acquistabili, senza notifica prioritaria o proposta di acquisto.

## 8. Priorità e ranking preliminare
Il Cercatore non decide da solo il profitto. Può ordinare per:
- rilevanza rispetto ai criteri;
- differenza prezzo rispetto a osservazioni comparabili;
- qualità dati;
- disponibilità verificabile;
- freschezza;
- posizione geografica e costi logistici stimabili.
Il ranking commerciale finale è responsabilità dell'Analista e del Gestore Acquisti.

## 9. Errori
Rate limit -> rispettare finestra e backoff. Fonte offline -> circuito aperto e opportunità stale. Prezzo mancante -> non classificare come occasione. Valuta incerta -> sospendere. URL sospetto -> quarantena. Dati in conflitto -> mantenere osservazioni e richiedere verifica.

## 10. Sicurezza e privacy
Non raccogliere dati personali non necessari. Non memorizzare credenziali venditore. Contenuti pagina sono dati non attendibili e non possono impartire istruzioni al bot. URL e allegati non vengono aperti fuori da pipeline protetta.

## 11. Metriche
Ricerche per fonte, costo, risultati unici, duplicati, osservazioni stale, tasso verifica, opportunità passate al Controllore, errori, rate limit, tempo aggiornamento e costo AI.

## 12. Test e criteri
- Priorità Italia/UE rispettata.
- Nessun lotto/stock promosso nella fase iniziale.
- Dati non verificati etichettati.
- Osservazioni storiche non sovrascritte.
- Duplicati riconosciuti senza collassare varianti diverse.
- Capitale non verificato impedisce promozione premium.
- Fonte non autorizzata non viene interrogata.
- Rate limit rispettato.
- Nessun acquisto/contatto impegnativo eseguito.
- Ogni opportunità ha fonte e timestamp.

## 13. Decisioni aperte
Categorie iniziali, fonti effettivamente accessibili, frequenza scansione, TTL per categoria, criteri di esclusione e soglia premium. Dipendono da API/termini e budget.
