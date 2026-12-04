# DD-30 — Specifica delle schermate e dei flussi Flutter

Versione: 0.1  
Stato: specifica UI funzionale; da verificare con widget e test su device  
Riferimenti: DD-18, DD-04, DD-07, DD-08, DD-12, DD-17, DD-23.

## 1. Obiettivo e principi

L'app è il pannello di controllo dell'Owner. Il design segue Apple Liquid Glass: tema chiaro iniziale, superfici traslucide, blur moderato, bordi sottili, profondità e animazioni fluide. La leggibilità e la comprensione degli stati prevalgono sull'effetto estetico. I dati importanti non devono essere nascosti dietro blur o trasparenze.

La UI non è un confine di sicurezza: ogni comando viene autorizzato dal backend. Nessun bottone deve simulare successo prima della risposta del server.

## 2. Navigazione primaria

Cinque aree:
1. Panoramica
2. Bot
3. Acquisti
4. Contabilità
5. Operazioni

La navigazione mantiene contesto e filtri quando possibile. Avvisi P1/P2 restano visibili globalmente. Le azioni pericolose richiedono conferma esplicita e riepilogo di impatto.

## 3. Panoramica

Componenti:
- stato generale: operativo, degradato, in pausa, simulazione;
- capitale commerciale iniziale e capitale libero verificato, con timestamp;
- budget AI 30 EUR/mese e infrastruttura 20 EUR/mese in indicatori separati;
- numero bot attivi/in pausa/errore;
- opportunità nuove, richieste in attesa, articoli in stock e ordini;
- avvisi e attività recenti.

Ogni valore mostra origine/ultimo aggiornamento. Se stale/offline, la UI mostra l'ultimo valore con etichetta esplicita e non lo usa per approvazioni.

## 4. Area Bot

Elenco dei dieci bot con:
- nome e descrizione;
- stato enable/disabled/paused/degraded/error;
- stato ultimo ciclo e timestamp;
- consumo AI del periodo e budget condiviso residuo;
- coda e task falliti quando disponibili;
- capability esterne abilitate/disabilitate.

Azioni:
- abilita/disabilita disponibilità;
- pausa/riprendi se il backend espone il comando;
- apri dettaglio, cronologia e log sanitizzati;
- visualizza motivazione di blocco.

Attivare un bot non autorizza azioni commerciali né collega account.

## 5. Area Acquisti

Tre viste: opportunità, confronto, richieste/approvazioni.

Scheda opportunità:
- prodotto e variante;
- prezzo e costo completo;
- venditore e fonte;
- data/ora dell'ultima osservazione;
- livello rischio e controlli;
- scenari Analista;
- capitale libero verificato;
- motivi di inclusione/esclusione.

Confronto:
- ordinamento per margine netto, ROI, rischio e rotazione;
- filtro per fonte, categoria e stato;
- evidenza delle ipotesi e comparabili.

Approvazione:
- un prodotto per richiesta;
- mostra venditore, articolo, variante, quantità, prezzo massimo, spese, totale, valuta, scadenza, prove, rischio e capitale prima/dopo;
- riepilogo non comprimibile e conferma esplicita;
- richiede autenticazione forte/MFA;
- dopo esito positivo mostra chiaramente che l'autorizzazione è registrata ma ordine/pagamento non sono stati eseguiti;
- se i dati sono cambiati o scaduti, impedisce il consenso e richiede aggiornamento.

## 6. Area Contabilità

Schede:
- capitale e liquidità;
- movimenti;
- riserve;
- spese previste;
- acquisti approvati;
- budget tecnici;
- report mensile.

Distinguere visivamente:
- verificato;
- importato ma non classificato;
- personale;
- non verificato;
- stimato.

Ogni cifra ha periodo, valuta e timestamp. Correzioni sono nuove registrazioni/storni; non cancellare movimenti storici.

## 7. Area Operazioni

Sezioni:
- magazzino: attesi, da confermare, disponibili, riservati, venduti, resi, quarantena;
- vendite: bozze, in approvazione, pubblicati, ordini, spedizioni, problemi;
- fotografo: originali, derivate, controlli qualità;
- segreteria: messaggi, bozze, approvazioni, quarantena;
- sistema: avvisi, backup, integrazioni, incidenti, manutenzioni.

Le funzioni non ancora implementate sono mostrate come "in progettazione/non disponibile", non come controlli finti.

## 8. Dettaglio opportunità e prodotto

Timeline unificata con:
- osservazioni fonte;
- controlli e prove;
- analisi e versione;
- richieste/approvazioni;
- ricezione;
- immagini;
- annunci;
- ordini;
- movimenti contabili;
- resi e incidenti.

Ogni evento mostra data, attore, origine, stato e link al dettaglio. Dati non verificati sono distinguibili dai fatti.

## 9. Stati UI standard

Ogni schermata deve gestire:
- loading iniziale;
- skeleton;
- empty state con spiegazione;
- stale data;
- offline;
- errore recuperabile;
- errore non recuperabile;
- permesso negato;
- conflitto versione;
- richiesta scaduta;
- azione in corso;
- successo confermato dal server.

Mai sostituire errore con valori zero o lista vuota se il dato non è stato caricato.

## 10. WebSocket e aggiornamento

WebSocket aggiorna badge e notifiche; REST ricarica lo stato autorevole. Al reconnect:
1. autenticazione sessione;
2. recupero cursor/event ID;
3. richiesta REST dei dati mancanti;
4. ripristino subscription;
5. deduplica eventi e controllo versione.

Se la connessione è persa, i comandi economici e sensibili sono disabilitati finché il backend non conferma sessione e dati aggiornati.

## 11. Notifiche

Priorità:
- P1: incidente critico, sospensione immediata e notifica urgente;
- P2: problema operativo che richiede attenzione;
- P3: informazione o attività ordinaria.

Le notifiche non devono esporre dati personali o finanziari in lock screen. Canali push/email restano da scegliere e configurare.

## 12. Accessibilità e privacy

- testo dinamico e contrasto adeguato;
- VoiceOver/TalkBack e focus accessibile;
- target touch adeguati;
- animazioni ridotte se richiesto dal sistema;
- non affidare lo stato al solo colore;
- schermate sensibili protette da autenticazione;
- token in secure storage;
- screenshot/preview app oscurabili per schermate riservate, se tecnicamente supportato;
- nessun dato sensibile in log client.

## 13. Modello di stato client

Repository separa API, DTO, dominio e UI. Controller espone stati immutabili. Ogni mutazione:
1. verifica prerequisiti locali non autoritativi;
2. invia comando con idempotency key e expected version;
3. mostra pending;
4. applica risposta server;
5. ricarica se conflitto o stato incerto;
6. mostra errore con correlation ID non sensibile.

Non applicare optimistic update a capitale, approvazioni, inventario o invii esterni.

## 14. Test UI

- screenshot test per tema chiaro/scuro e dimensioni;
- widget test per tutti gli stati;
- accessibilità e contrasto;
- deep link a dettaglio senza bypass autorizzazione;
- offline/stale e riconnessione;
- doppio tap su approvazione;
- richiesta scaduta e prezzo cambiato;
- budget aggiornato in tempo reale;
- avviso P1 e acknowledgement;
- VoiceOver/TalkBack;
- performance scroll e blur su device supportati.

## 15. Criteri di rilascio UI

Nessuna schermata economica può andare in produzione senza test dei dati stale, permessi, doppio invio, conflitto e audit. Ogni funzione non implementata deve essere chiaramente disabilitata e documentata. La UI non deve mai suggerire che un acquisto, invio o pagamento sia avvenuto quando esiste solo un'approvazione o una bozza.
