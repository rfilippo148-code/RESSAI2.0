# Specifica funzionale approvata — baseline RESSAI

Questo documento traduce le decisioni di progetto concordate in requisiti verificabili. Un requisito scritto qui non implica che la relativa funzione sia già implementata.

## Obiettivi e stack
- App mobile Flutter con stile Apple Liquid Glass: superfici chiare traslucide, blur morbido, riflessi e bordi discreti, profondità e animazioni fluide, leggibilità prioritaria.
- Backend Python/FastAPI; PostgreSQL come fonte di verità; Redis per code/cache/coordinamento; REST per comandi e dati, WebSocket per aggiornamenti in tempo reale.
- AI modulare multi-modello: selezione modello per compito e capacità, con limiti di costo e fallback controllati.
- Dati applicativi, database, foto, documenti, log e backup devono rimanere nell'UE. Valutare contratti, subfornitori, accessi e trasferimenti, non soltanto la regione del server.

## I dieci bot
1. **Vendite:** catalogo e flusso vendita, ordini, stato trattative e coordinamento con magazzino.
2. **Magazzino:** inventario, disponibilità, ubicazioni, preparazione, spedizioni e resi.
3. **Contabilità:** entrate/uscite, riconciliazioni, bilanci, dashboard in tempo reale, report mensile, archivio documentale e fascicolo mensile per il commercialista. Gestisce riserve virtuali per fiscalità, sicurezza e crescita.
4. **Gestore Acquisti:** raccoglie opportunità, verifica budget e controlli, prepara richieste e coordina gli altri bot. Non effettua mai un acquisto senza approvazione umana individuale.
5. **Cercatore:** priorità Italia ed Europa; inizialmente prodotti singoli. Lotti, stock e liquidazioni solo in fase successiva. Può evidenziare prodotti premium solo quando la Contabilità conferma capitale libero reale, al netto di riserve, spese previste e impegni approvati.
6. **Controllore:** verifica venditore, affidabilità, frodi, provenienza, condizioni, garanzie e rischi.
7. **Analista:** valuta prezzi, domanda, costi completi, commissioni, margini, rischi e convenienza.
8. **Fotografo:** supporta acquisizione/controllo immagini, preparazione schede e bozze annunci; pubblicazioni soggette alle policy di approvazione.
9. **Segreteria:** bozze e gestione comunicazioni, ricevute, tracking e documenti; coda invio idempotente, prevenzione duplicati, registro non alterabile, scansione antivirus/sandbox, verifica mittenti/link, quarantena e approvazioni per messaggi delicati.
10. **Controllo Sistema:** metriche CPU, memoria, storage, database, code, errori, latenza, consumi, anomalie, previsione guasti, backup e test ripristino. Preferire metriche e regole deterministiche all'uso superfluo di AI.

I bot sono progettati per disponibilità H24, con pausa globale. Le notifiche devono concentrarsi sugli eventi importanti: acquisti da approvare, errori bloccanti, anomalie gravi e problemi di sicurezza.

## Regole finanziarie
- Capitale commerciale iniziale: **500 EUR**.
- Budget AI iniziale: **30 EUR/mese**, condiviso tra i dieci bot.
- Budget infrastruttura: **20 EUR/mese**, separato dal budget AI. Totale tecnico iniziale pianificato: 50 EUR/mese, da verificare sui costi effettivi.
- Ogni aumento di budget richiede avviso preventivo e autorizzazione esplicita.
- Il capitale commerciale non copre automaticamente i costi tecnici. Eventuale uso eccezionale solo con consenso esplicito; priorità agli utili netti effettivamente realizzati.
- Esaurito il budget AI: ridurre/limitare attività e scegliere modelli più economici; mai sforare automaticamente.
- La Contabilità calcola in tempo reale il capitale effettivamente disponibile, sottraendo riserve fiscali/sicurezza/crescita, spese previste e acquisti approvati. Il Gestore Acquisti aggiorna automaticamente il proprio budget su questo dato.
- Ogni singolo acquisto continua a richiedere approvazione umana, anche dopo l'avvio reale.

## Simulazione e rilascio
- Tutti i dieci bot vengono avviati insieme nella fase di simulazione, con integrazioni abilitate progressivamente secondo sicurezza.
- Simulazione minima: **14 giorni**. Nessun acquisto, pagamento, ordine, invio email o altra operazione reale. Se emergono problemi, prolungare.
- Alla fine: rapporto automatico di risultati, errori, sicurezza, costi e anomalie. Passaggio al reale solo con approvazione finale esplicita.
- Dopo l'avvio reale: monitoraggio intensivo per **60 giorni**, poi monitoraggio continuo ordinario.
- Prima dell'uso reale: test completi e approvazione per ogni integrazione esterna.

## Infrastruttura, capacità e backup
- Se il server è insufficiente: prima ottimizzare autonomamente le risorse; poi ridurre attività non essenziali; infine proporre un potenziamento con costi e motivazione. Nessun aumento senza autorizzazione.
- Backup avanzati: copie frequenti del database, backup giornaliero completo, seconda copia indipendente (preferenza Scaleway in UE), cifratura, controlli integrità e test di ripristino.
- Retention iniziale dei backup: **90 giorni**. Documenti amministrativi e fiscali seguono tempi di conservazione previsti dalla legge.
- Dominio ed email aziendale sono rinviati; nella fase iniziale privilegiare opzioni gratuite/economiche.

## Limiti di sicurezza
- Nessuna autonomia per spese, pagamenti, ordini o impegni economici.
- Le approvazioni sono specifiche, registrate e non riutilizzabili; una modifica sostanziale dell'ordine richiede nuova approvazione.
- Pause, revoche e blocchi di sicurezza devono prevalere sulle richieste dei bot.
- Nessuna credenziale, password, token o dato di pagamento nei log o nel repository.
