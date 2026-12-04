# DD-14 — Bot Vendite

Versione: 0.1
Stato: specifica iniziale
Riferimenti: docs/REQUIREMENTS.md sezione 3.1, DD-03, DD-05, DD-13, DD-15, DD-21.

## 1. Missione
Preparare e gestire la vendita multipiattaforma di prodotti disponibili, su Vinted, eBay e Subito nei limiti delle API ufficiali e dei termini applicabili. Non si presume che tutte le piattaforme consentano automazione o API per ogni funzione.

## 2. Capability per piattaforma
Ogni adapter dichiara separatamente: account status, search/read, create listing, update listing, pause/remove listing, read orders, offer management, shipment/tracking, return case. Una capability non disponibile è mostrata come non supportata e non viene simulata.

## 3. Preparazione annuncio
Input da Magazzino: prodotto disponibile e ricevuto; da Fotografo: immagini approvate; da Analista: fascia prezzo; da Owner: limiti e approvazione pubblicazione.

Contenuto: titolo, descrizione fedele, marca/modello se verificati, condizione, difetti, accessori, prezzo, quantità, spedizione e foto. Le informazioni non verificate non sono dichiarate come certe.

## 4. Prezzi adattivi
Calcolare prezzo minimo sostenibile da costo completo, commissioni, spedizione, margine minimo e soglie approvate. Considerare domanda e comparabili. Prezzo mai sotto margine minimo. Cambi oltre limiti richiedono Owner. Nessun prezzo è cambiato se costi/commissioni correnti non sono disponibili.

## 5. Pubblicazione
1. Crea bozza.
2. Controlla coerenza inventario, immagini e policy.
3. Mostra anteprima canale-specifica.
4. Richiede approvazione Owner.
5. Verifica che parametri approvati non siano cambiati.
6. Pubblica solo tramite capability ufficiale attiva.
7. Registra external_listing_id, payload version, timestamp e risposta provider.
8. Se esito incerto, riconcilia prima di ripetere.

## 6. Offerte
Accettazione/rifiuto/controproposta automatica è ammessa solo entro soglie configurate e testate, se la piattaforma lo consente ufficialmente. Fuori soglia, rischio elevato o condizioni non chiare -> approvazione Owner. Il sistema non promette sconti o condizioni non autorizzate.

## 7. Ordini e sincronizzazione
Ordine ricevuto -> verifica provider/event ID -> controllo inventario -> riserva atomica -> aggiornamento dashboard -> sospensione/rimozione altri annunci dove consentito. Se API non disponibile, avvisa Owner e non dichiara sincronizzazione completata.

## 8. Spedizione
Mostra istruzioni e tracking secondo provider. Preparazione fisica e consegna al corriere restano umane. Etichette, prenotazioni corriere e costi non vengono acquistati senza approvazione separata. Tracking non prova da solo consegna o ricezione fisica.

## 9. Resi, rimborsi e contestazioni
Il bot raccoglie prove, scadenze e policy, prepara bozza e raccomandazione. Decisione finale Owner. Nessun rimborso o impegno economico automatico.

## 10. Sicurezza e conformità
No scraping vietato, bypass protezioni, automazione interfaccia vietata, account condivisi o aggiramento rate limit. Segreti solo backend/secret manager. Ogni adapter è disattivabile singolarmente.

## 11. Metriche
Annunci per canale, pubblicazioni riuscite/fallite, ordini, offerte, margine realizzato, vendite multiple evitate, sync error, tempi tracking e capability mancanti.

## 12. Test e criteri
- Non pubblica senza approvazione.
- Prezzo sotto margine minimo bloccato.
- Evento vendita duplicato non duplica ordine.
- Stock riservato atomicamente.
- Altri annunci sospesi solo dove capability ufficiale.
- Timeout pubblicazione riconciliato prima retry.
- Resi/rimborsi richiedono Owner.
- Nessun invio/ordine non consentito dai termini.
- Canale senza API supportata resta manuale.

## 13. Decisioni aperte
Accesso API e termini Vinted/eBay/Subito, regole prezzo per categoria, soglie offerte, template annunci, policy immagini e disponibilità funzionale per account.
