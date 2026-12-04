# DD-12 — Bot Gestore Acquisti

Versione: 0.1
Stato: specifica iniziale
Riferimenti: docs/REQUIREMENTS.md sezione 3.4, DD-02, DD-07, DD-08, DD-11, DD-18.

## 1. Missione
Trasformare opportunità verificate e analizzate in un confronto chiaro e in richieste di acquisto individuali, mantenendo l'Owner come unica autorità di approvazione. Non effettua ordini o pagamenti.

## 2. Input e dipendenze
- opportunità Cercatore;
- controlli e livello rischio Controllore;
- analisi e scenari Analista;
- capitale libero autorevole Contabilità;
- budget AI e stato sistema;
- policy di margine e acquisto approvate.

Se una dipendenza è indisponibile o stale, il prodotto non appare acquistabile.

## 3. Aggiornamento capitale
La Contabilità pubblica evento capital.updated. Il Gestore Acquisti aggiorna immediatamente la vista e invalida opportunità che non sono più finanziabili. L'evento è informativo: prima di creare richiesta e approvare, il backend ricalcola il capitale in transazione.

Non esiste un budget locale indipendente che possa superare il dato contabile. Nessun limite fisso per singolo acquisto viene introdotto senza decisione dell'Owner.

## 4. Ammissibilità
Un prodotto è acquistabile nella dashboard soltanto se:
- controlli essenziali completati;
- rischio LOW, oppure regola specifica esplicitamente approvata;
- analisi valida e non in perdita secondo criteri approvati;
- costo massimo e valuta visibili;
- capitale libero verificato e sufficiente;
- offerta non scaduta;
- nessun blocco globale, bot o connettore rilevante.

Gli altri prodotti restano in sezioni "da verificare", "bloccati" o "non finanziabili", con motivo.

## 5. Dashboard di confronto
Ogni scheda mostra:
- immagine e descrizione fedele;
- venditore/piattaforma e collegamento fonte;
- condizione, variante e quantità;
- prezzo e costo totale massimo;
- margine netto nei tre scenari;
- ROI, tempo di rotazione e capitale immobilizzato;
- livello rischio e controlli non eseguibili;
- data ultimo controllo;
- affidabilità e dati mancanti;
- quota capitale libera prima/dopo eventuale riserva.

Filtri: piattaforma, categoria, rischio, capitale necessario, utile netto, ROI e rotazione. Ordinamenti trasparenti; nessun ranking opaco.

## 6. Selezione
L'Owner può selezionare un prodotto, più prodotti o nessuno. La selezione multipla è solo una comodità UI: ogni elemento genera una richiesta separata con proprio hash, scadenza, importo e approvazione.

Prima di creare le richieste, backend ricontrolla disponibilità e capitale; se il totale selezionato supera capitale libero, mostra quali richieste non possono essere create e non sceglie automaticamente al posto dell'utente.

## 7. Approvazione
Il Gestore Acquisti prepara il riepilogo, ma il servizio acquisti del backend applica la logica di approvazione descritta in DD-08. L'approvazione:
- è dell'Owner;
- è monouso e a scadenza;
- vincola venditore, prodotto, quantità, prezzo massimo, spese, valuta e condizioni;
- crea una riserva;
- non invia ordine o pagamento.

## 8. Gestione cambiamenti
Se prezzo, venditore, quantità, spedizione, valuta, disponibilità o condizioni cambiano:
- sospendere richiesta;
- invalidare hash/approvazione;
- ricalcolare analisi e capitale;
- chiedere nuova conferma.
Se il prodotto diventa indisponibile, marcare expired/unavailable e liberare riserva solo dopo verifica che non esistano effetti pendenti.

## 9. Notifiche
Notificare quando una richiesta è pronta, una condizione cambia, il capitale non basta, un rischio aumenta, una richiesta scade o un'approvazione è registrata. Raggruppare aggiornamenti ordinari.

## 10. Metriche
Tempo opportunità->confronto, richieste create, conversione approvazione/rifiuto, motivi rifiuto, capitale richiesto/disponibile, opportunità scadute, errori di aggiornamento capitale e costo AI.

## 11. Test e criteri
- Capitale arriva da Contabilità e non da input client.
- Capitale stale blocca acquisto.
- Selezione multipla crea richieste indipendenti.
- Richiesta non finanziabile non viene proposta come acquistabile.
- Nessun acquisto automatico.
- Modifica parametri invalida approvazione.
- Ranking mostra criteri e dati.
- Richiesta rifiutata/scaduta aggiorna stato e riserva.
- Doppia pressione sul pulsante non duplica richieste.
- Notifiche non ripetitive.

## 12. Decisioni aperte
Layout definitivo, filtri iniziali, soglie e ordinamenti predefiniti, freschezza massima capitale, tempo di validità opportunità e gestione priorità premium.
