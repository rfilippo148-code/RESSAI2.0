# DD-18 — App Flutter, UX e comportamento client

Versione: 0.1
Stato: specifica iniziale
Riferimenti: docs/REQUIREMENTS.md sezione 8, docs/MASTER_DESIGN.md, DD-02, DD-04.

## 1. Obiettivo
Definire l'app multipiattaforma Flutter per controllare RESSAI da iPhone, Android e computer. La UX usa Apple Liquid Glass: tema chiaro iniziale, superfici traslucide, blur morbido, riflessi/bordi discreti, profondità e animazioni fluide, mantenendo leggibilità e accessibilità.

## 2. Navigazione principale
Cinque aree:
1. Panoramica.
2. Bot.
3. Contabilità.
4. Acquisti.
5. Operazioni.

Sezioni secondarie: dettaglio prodotto, opportunità, ordini, magazzino, messaggi, alert, report, impostazioni, sicurezza, dispositivi e audit.

## 3. Panoramica
Mostra:
- capitale commerciale libero e data aggiornamento;
- liquidità, utile e andamento;
- stato modalità Simulation/Production;
- stato globale e pause;
- dieci bot con stato e attività;
- avvisi prioritari;
- vendite/magazzino e richieste in attesa;
- grafici interattivi e andamento budget AI/infrastruttura.

Dati stale o non verificati devono essere evidenziati. Non usare indicatori verdi se stato sconosciuto.

## 4. Schermata Bot
Elenco dei dieci bot con stato, ultima esecuzione, salute, task in coda, costo AI e pulsante attiva/disattiva. Attivazione non autorizza funzioni esterne: capability e approvazioni restano separate. Dettaglio bot mostra descrizione, permessi, attività, errori, log redatti, policy version e controlli pausa.

## 5. Contabilità
Mostra saldo verificato e timestamp, capitale investito, capitale libero, riserve, spese previste, acquisti approvati, ricavi, costi, utile, movimenti da classificare e report mensili. Separare dati confermati da stime. Nessun comando di pagamento.

## 6. Acquisti
Confronto interattivo con selezione uno/più/nessuno. Ogni scheda mostra prodotto, venditore, piattaforma, prezzo totale, margini per scenario, ROI, rotazione, rischio, confidenza, ultimo controllo e capitale residuo. L'approvazione è schermata dedicata con parametri completi e conferma esplicita per singola richiesta.

## 7. Operazioni
Alert, incidenti, stato integrazioni, backup, attività, task sospesi, quarantena e approvazioni comunicazioni. Le azioni pericolose richiedono conferma, motivazione e autenticazione recente.

## 8. Design system Liquid Glass
- Fondo chiaro e gerarchia visiva pulita.
- Card traslucide con blur controllato.
- Bordi e riflessi sottili, non decorativi eccessivi.
- Ombre leggere e profondità.
- Animazioni brevi e fluide, ridotte con preferenza sistema.
- Contrasto testo e controlli conforme accessibilità.
- Stati non comunicati solo dal colore; icona/testo sempre presenti.
- Grafici con unità, periodo, fonte e tooltip.
- Layout adattivo per telefono, tablet e desktop.

## 9. Stati UI
Ogni schermata gestisce loading, empty, stale, offline, error, permission denied, partial data e retry. Un dato assente non viene mostrato come zero. Un comando in attesa non viene presentato come completato.

## 10. Offline e cache
Cache read-only con timestamp e indicatore offline. Nessuna approvazione economica, modifica permessi, pubblicazione o comunicazione sensibile offline. Al reconnect, il client ricarica REST e riconcilia gli eventi persi.

## 11. REST e WebSocket
REST per letture autorevoli e comandi. WebSocket per notifiche/eventi. Dopo reconnect, refresh REST. Eventi duplicati o fuori ordine non modificano direttamente stato contabile; il client aggiorna viste dal server.

## 12. Sicurezza client
- Token in secure storage nativo.
- Nessun segreto provider nel bundle.
- Protezione screenshot/clipboard per schermate sensibili dove supportato e deciso.
- Timeout sessione e logout server-side.
- App lock/biometria secondo provider e policy.
- Deep link allowlist e validazione.
- Nessuna informazione sensibile in crash report.
- Notifiche push minimizzate, senza dati bancari o personali.

## 13. Notifiche
Solo acquisti da approvare, errori bloccanti, anomalie gravi, sicurezza, intervento fisico, backup/restore fallito. Raggruppare ripetizioni. Preferenze non possono nascondere avvisi critici.

## 14. Personalizzazione
L'utente può mostrare/nascondere pannelli e ripristinare layout. Non può nascondere permanentemente stato sicurezza, capitale libero, modalità, pause o richieste di approvazione.

## 15. Accessibilità e localizzazione
Italiano iniziale, formati locali e valuta esplicita; supporto futuro altre lingue. Font scalabili, screen reader, target touch adeguati, contrasto, reduced motion e navigazione tastiera desktop.

## 16. Test e criteri
- Tutte le viste gestiscono offline/stale/error.
- Nessun comando sensibile offline.
- Reconnect recupera stato REST.
- App non contiene chiavi provider.
- Dati stale sono etichettati.
- Approvazione mostra parametri vincolanti.
- Ogni richiesta multipla genera approvazioni distinte.
- Layout leggibile su mobile e desktop.
- Accessibilità e reduced motion testati.
- Push non espone dati sensibili.

## 17. Decisioni aperte
Iconografia definitiva, grafici, tema scuro eventuale, provider push, gestione biometria, schermate desktop, preferenze layout persistenti e policy screenshot.
