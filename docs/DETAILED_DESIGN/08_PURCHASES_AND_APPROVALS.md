# DD-08 — Opportunità, acquisti e approvazioni individuali

Versione: 0.1
Stato: specifica iniziale
Riferimenti: docs/REQUIREMENTS.md, docs/MASTER_DESIGN.md, DD-02, DD-03, DD-04, DD-07.

## 1. Obiettivo
Definire il percorso completo dalla scoperta di un prodotto alla decisione umana di acquisto, mantenendo separati ricerca, controllo, analisi, confronto, approvazione e qualsiasi eventuale esecuzione esterna futura.

## 2. Regole non negoziabili
- Capitale commerciale iniziale 500 EUR.
- La Contabilità determina il capitale realmente libero.
- Il Gestore Acquisti aggiorna il proprio budget in tempo reale, ma ricontrolla il capitale al momento dell'approvazione.
- Nessun limite fisso arbitrario per singolo acquisto: limite effettivo è il capitale libero verificato, al netto di impegni e riserve.
- Ogni prodotto richiede approvazione individuale.
- Se l'utente seleziona più prodotti, il sistema crea richieste e approvazioni separate.
- Nessun ordine o pagamento automatico.
- L'approvazione è consenso circoscritto, non ordine e non permesso generale.
- Qualunque variazione sostanziale richiede nuova approvazione.
- Opportunità premium solo quando il capitale libero è sufficiente e verificato.

## 3. Pipeline opportunità
1. Cercatore acquisisce osservazione da fonte consentita.
2. Sistema normalizza prodotto, variante, prezzo, valuta, disponibilità e spedizione.
3. Deduplica e collega osservazioni alla stessa opportunità.
4. Controllore verifica venditore, condizioni, autenticità, protezioni e rischi.
5. Analista calcola costo completo, margini, scenari e rotazione.
6. Contabilità fornisce capitale libero e freschezza del dato.
7. Gestore Acquisti applica criteri di ammissibilità e presenta il confronto.
8. Owner seleziona uno, più o nessun prodotto.
9. Per ogni selezione viene creata una richiesta separata.
10. Backend ricontrolla ogni richiesta e mostra i parametri vincolanti.
11. Owner approva o rifiuta individualmente.
12. Approvazione crea una riserva contabile e un audit; non invia ordini o pagamenti.

## 4. Requisiti di una opportunità
Ogni opportunità deve mostrare:
- prodotto, variante, condizione e quantità;
- piattaforma, URL/riferimento e venditore;
- prezzo osservato, valuta e timestamp;
- spedizione, commissioni e altri costi noti;
- disponibilità e sua qualità;
- evidenze e fonti;
- rischio e controlli non eseguibili;
- scenari prudente/realistico/ottimistico;
- margine netto stimato, ROI e tempo rotazione;
- capitale richiesto;
- affidabilità e dati mancanti;
- scadenza dell'offerta e ultima verifica.

Dati mancanti non vengono trasformati in valori certi. Le stime sono marcate.

## 5. Ammissibilità
Un'opportunità può entrare nel confronto acquistabile soltanto se:
- non è scaduta;
- il rischio non è alto;
- le verifiche essenziali sono concluse;
- costo totale e valuta sono noti o esplicitamente marcati come intervallo con policy approvata;
- analisi non indica perdita secondo soglie approvate;
- capitale libero è verificato e sufficiente;
- fonte è autorizzata;
- nessun blocco di sistema o budget è attivo.

Rischio medio o dati incompleti possono apparire in sezione "da approfondire", non tra le proposte acquistabili.

## 6. Confronto Gestore Acquisti
La schermata confronto mostra per prodotto:
- costo totale massimo;
- prezzo di rivendita stimato e fonte;
- margine netto nei tre scenari;
- ROI e capitale immobilizzato;
- tempo di rotazione stimato;
- rischio e livello confidenza;
- venditore e protezione disponibile;
- data ultimo controllo;
- motivi per cui è raccomandato o escluso.

Ordinamenti possibili: utile netto, ROI, velocità, rischio e capitale necessario. La classifica non deve nascondere prodotti bloccati né confondere scenario ottimistico con previsione.

## 7. Creazione richiesta
La richiesta congela una versione dei parametri: venditore, piattaforma, prodotto, variante, quantità, prezzo massimo, spese, valuta, destinazione, scadenza, evidenze, hash e importo riserva.

Ogni modifica sostanziale crea una nuova versione e invalida l'approvazione precedente. Richieste multiple non condividono una singola approvazione.

## 8. Flusso di approvazione
1. App mostra scheda completa, rischio, totale massimo, scadenza e capitale residuo previsto.
2. Owner conferma in modo esplicito.
3. Server verifica MFA/sessione e ruolo.
4. Server ricontrolla fonte, prezzo e disponibilità se tecnicamente possibile.
5. Server verifica hash e versione.
6. Server ricalcola capitale libero con lock.
7. Server crea approvazione monouso e riserva individuale nella stessa transazione.
8. Audit e notifica vengono registrati.
9. Stato visualizzato: approvazione registrata; nessun ordine o pagamento effettuato.

Se il prezzo è cambiato o la disponibilità non è più verificabile, la richiesta torna a revisione e richiede nuova conferma.

## 9. Riserve e riconciliazione
- La riserva è legata a una sola richiesta.
- Le richieste concorrenti competono sullo stesso capitale con transazione/lock.
- Rifiuto/scadenza libera riserva soltanto se non esistono effetti esterni pendenti.
- Se in futuro un connettore venisse autorizzato, il suo esito incerto mantiene la riserva in stato disputed finché riconciliato.
- Nessun retry ordine o pagamento senza nuova decisione e specifica autorizzativa.
- Un eventuale futuro ordine richiederà un progetto separato, capability dedicata e consenso esplicito; non è incluso nell'approvazione attuale.

## 10. Criteri di blocco
Bloccare se:
- capitale non aggiornato o non verificato;
- prezzo/valuta/quantità cambia;
- venditore cambia;
- richiesta scaduta;
- rischio alto o controlli essenziali mancanti;
- margine sotto soglia;
- budget o sistema in blocco;
- hash/versione non coincidono;
- approvazione già consumata o revocata;
- provider/fonte non autorizzato.

La motivazione deve essere visibile all'Owner e registrata.

## 11. Notifiche
Notificare solo quando:
- richiesta pronta per approvazione;
- prezzo o disponibilità cambia sostanzialmente;
- rischio sale o opportunità viene bloccata;
- richiesta scade;
- capitale libero cambia e modifica l'ammissibilità;
- approvazione è registrata o rifiutata;
- riconciliazione richiede intervento.

Raggruppare eventi ripetitivi e non inviare notifiche promozionali.

## 12. Test e criteri di accettazione
- Una selezione multipla crea richieste distinte.
- Un'approvazione non autorizza un altro prodotto.
- Cambio di prezzo/venditore/quantità invalida l'approvazione.
- Due approvazioni concorrenti non superano capitale libero.
- Nessun ordine/pagamento viene inviato dal flusso.
- Opportunità premium non compare acquistabile senza capitale libero verificato.
- Dati incompleti o rischio alto bloccano.
- Richiesta scaduta non è approvabile.
- Replay non duplica riserva o approvazione.
- Ogni decisione ha audit e motivazione.

## 13. Decisioni aperte
Soglie minime margine/ROI/rotazione, intervallo accettabile per costi non noti, frequenza di refresh per fonte, criteri di ranking, durata standard delle richieste e presentazione valuta multipla. Devono essere decise esplicitamente; non sono inventate in questa specifica.
