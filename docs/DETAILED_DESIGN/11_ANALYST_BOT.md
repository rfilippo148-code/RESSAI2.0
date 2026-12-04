# DD-11 — Bot Analista

Versione: 0.1
Stato: specifica iniziale
Riferimenti: docs/REQUIREMENTS.md sezione 3.7, DD-03, DD-06, DD-07, DD-08.

## 1. Missione
Valutare sostenibilità economica di ogni opportunità e prodotto con calcolo completo dei costi, stime trasparenti, scenari, rischio, rendimento e velocità di rotazione. L'Analista raccomanda o blocca secondo criteri approvati, ma non autorizza acquisti.

## 2. Input
- prezzo e disponibilità osservati;
- condizione e variante;
- spedizione in ingresso;
- commissioni di acquisto/pagamento;
- costi piattaforma e vendita;
- spedizione in uscita e imballaggio;
- imposte/oneri applicabili secondo configurazione validata;
- costo atteso resi/rimborsi;
- cambio valuta e costo conversione;
- storico vendite concluse comparabili;
- domanda, concorrenza e tempo di permanenza;
- valutazione rischio Controllore;
- capitale e costo opportunità.

Ogni input ha fonte, data e qualità. Annunci attivi non sono equivalenti a vendite concluse.

## 3. Modello costo
Costo totale di acquisizione = prezzo acquisto + spedizione ingresso + commissioni acquisto + oneri/importazione applicabili + conversione + costi accessori.

Costo totale vendita = commissioni marketplace + commissioni pagamento + spedizione uscita a carico venditore + imballaggio + costo resi/rimborsi atteso + altri costi pertinenti.

Ricavo netto stimato = prezzo vendita stimato meno costi vendita.

Utile netto gestionale = ricavo netto stimato meno costo totale di acquisizione e costi attribuibili.

Margine percentuale = utile netto / ricavo netto, se denominatore positivo.
ROI = utile netto / capitale totale impegnato, se capitale positivo.

Tutte le formule usano Decimal e valuta normalizzata. Cambi e imposte sono indicati come stime finché non confermati.

## 4. Scenari
- Prudente: prezzo vendita basso supportato da comparabili conclusi, tempi lunghi, costi e rischio conservativi.
- Realistico: stima centrale basata su dati comparabili e freschi.
- Ottimistico: limite favorevole plausibile, mai usato da solo per autorizzare.
Ogni scenario espone ipotesi e numero/qualità dei comparabili. Se i dati sono insufficienti, lo scenario è "non stimabile".

## 5. Prezzo di rivendita
Preferire vendite concluse e comparabili per modello, variante, condizione e periodo. Separare piattaforme e geografie. Gli annunci attivi sono indicatore di concorrenza, non prezzo realizzato. Rimuovere outlier con regole documentate e conservare la spiegazione.

## 6. Rotazione e rischio
Stima giorni alla vendita e probabilità di invenduto usando storico disponibile. Mostrare intervallo e confidenza. Valutare capitale immobilizzato, liquidità, volatilità prezzo, resi, autenticità, venditore e protezione. Non inventare dati storici mancanti.

## 7. Regole di blocco
- Se scenario prudente/realistico non rispetta le soglie minime approvate, segnala non raccomandato.
- Se perdita in ogni scenario plausibile, blocca proposta di acquisto.
- Se costo essenziale mancante, risultato non conclusivo.
- Se Controllore HIGH/UNVERIFIED, non raccomanda.
- Se capitale libero insufficiente, non propone come acquistabile.
- Non modifica capitale, budget o soglie autonomamente.

Le soglie minime di margine, ROI e giorni di rotazione devono essere definite dall'Owner; non sono inventate nel documento.

## 8. Output
AnalysisReport: cost_breakdown, comparables, scenario_values, margin, net_profit, ROI, turnover_range, risk_summary, data_quality, assumptions, confidence, currency, calculated_at, valid_until e policy_version.

## 9. Spiegabilità
Ogni cifra deve essere ricostruibile da input e formula. UI distingue verificato, stimato, ipotizzato e mancante. L'Analista spiega quali fattori cambiano maggiormente il risultato e perché un prodotto è escluso.

## 10. Metriche
Errore stima vs vendite concluse, coverage comparabili, percentuale dati mancanti, margine realizzato vs previsto, rotazione prevista vs effettiva, costo AI e tempo calcolo.

## 11. Test e criteri
- Decimal e arrotondamenti per valuta.
- Nessun doppio conteggio costo.
- Commissioni/spedizioni incluse.
- Annunci attivi distinti da vendite concluse.
- Scenario ottimistico non guida da solo il ranking.
- Dati insufficienti producono non stimabile.
- Perdita secondo criteri approvati blocca.
- Report riproducibile con stesso input/versione.
- Nessuna modifica capitale o approvazione.
- Ogni stima mostra fonti e timestamp.

## 12. Decisioni aperte
Soglie minime margine/ROI, metodi statistici, periodo comparabili, trattamento IVA/oneri, costi resi, tasso cambio, regole outlier e fonti dati concluse.
