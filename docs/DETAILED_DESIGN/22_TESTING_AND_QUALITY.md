# DD-22 — Piano di test, qualità e criteri di accettazione

Versione: 0.1
Stato: specifica iniziale
Riferimenti: DD-01 fino a DD-21, docs/MASTER_DESIGN.md.

## 1. Obiettivo
Stabilire evidenze oggettive per dichiarare un componente progettato, implementato, collaudato e pronto al rilascio. Una pipeline verde non sostituisce test reali di sicurezza, device, restore o simulazione.

## 2. Livelli di test
1. Unit: funzioni pure, calcoli, transizioni, policy, normalizzazione e validazione.
2. Component: servizi di dominio con repository e mock dipendenze.
3. Integration: PostgreSQL, Redis, Celery, storage, LiteLLM mock e adapter.
4. Contract: OpenAPI, payload eventi, webhook e provider sandbox.
5. Concurrency: capitale, riserve, stock, idempotenza, webhook e invii.
6. Security: auth, RBAC, session revocation, replay, injection, file malevoli, secret scanning e rate limit.
7. End-to-end: flussi completi tra bot e app.
8. Recovery: backup, restore, rollback, incident response e riconciliazione.
9. Device: iOS/Android, notifiche, storage sicuro, lifecycle, offline/reconnect e accessibilità.
10. Load/soak: stabilità, code, memoria, latenza e costi per carico simulato.

## 3. Test end-to-end obbligatori
- Opportunità: ricerca -> controlli -> analisi -> capitale -> confronto -> richiesta -> approvazione -> riserva, senza ordine/pagamento.
- Ricezione: tracking -> richiesta conferma -> conferma Owner -> inventario -> fotografo -> bozza annuncio -> approvazione.
- Vendita: ordine verificato -> prenotazione stock -> sincronizzazione canali consentiti -> tracking -> contabilità.
- Segreteria: ricezione -> scansione -> quarantena/bozza -> approvazione -> invio sandbox -> audit.
- Sistema: alert -> contenimento -> pausa -> diagnosi -> recovery -> verifica -> post-mortem.
- Budget: prenotazione -> consumo -> conguaglio -> soglia -> sospensione attività discrezionali.

## 4. Test di sicurezza negativi
Per ogni endpoint sensibile provare:
- non autenticato;
- sessione scaduta/revocata;
- ruolo errato;
- scope mancante;
- risorsa di altro utente;
- token replay;
- idempotency collision;
- parametri alterati;
- stato non valido;
- policy engine indisponibile;
- ambiente errato;
- secret mancante;
- modalità Simulation.

Esito atteso: deny/quarantine e audit, mai fallback permissivo.

## 5. Concorrenza
- Due approvazioni simultanee competono sullo stesso capitale.
- Due vendite simultanee competono sulla stessa quantità.
- Webhook duplicati o fuori ordine.
- Doppio tap app con stessa chiave.
- Worker crash dopo chiamata provider ma prima commit.
- Dispatcher crash dopo commit e prima publish.
- Invio email con timeout ambiguo.
- Prenotazioni AI concorrenti vicino al limite mensile.

Verificare che non vi siano doppie spese, doppie vendite o perdita di eventi.

## 6. Test privacy e dati
- Log redatti.
- Nessun segreto in repository/artefatti.
- Dati personali minimizzati verso AI.
- Accesso storage per scope.
- Retention applicata.
- Export/cancellazione conforme a policy e obblighi.
- Backup e telemetria UE verificati.

## 7. Test di accettazione per bot
Ogni bot ha test specifici nei rispettivi DD-09..DD-17. Il superamento dei test di un bot non autorizza gli altri né attiva connettori.

## 8. Qualità CI
Pipeline minima:
- formatting/lint;
- static type check;
- unit tests;
- integration tests con servizi effimeri;
- migration test su DB vuoto e versione precedente;
- Flutter analyze e widget tests;
- dependency and secret scanning;
- container/config validation;
- OpenAPI compatibility;
- coverage report per moduli critici.

Le soglie coverage vanno definite per package; copertura alta non sostituisce qualità dei casi.

## 9. Evidenze
Ogni test registra: test_id, versione commit, ambiente, data, input sintetico, risultato, log redatto, artefatti, responsabile e issue aperte. I test falliti non si cancellano: si collegano alla correzione e al nuovo run.

## 10. Gate qualità
- Nessun test critico fallito o flaky non spiegato.
- Nessuna vulnerabilità critica/alta senza mitigazione approvata.
- Nessun segreto esposto.
- Nessun acquisto/pagamento/invio reale in Simulation.
- Migrazioni e restore verificati.
- App installata e provata su dispositivi supportati.
- Costi misurati dentro i limiti.
- Tutti i flussi critici tracciabili.

## 11. Test e criteri di accettazione DD-22
Il piano è accettato quando ogni requisito critico ha almeno un test identificabile, ogni test ha un risultato persistente, i test di concorrenza sono automatizzati e le prove manuali/device/restore sono registrate.

## 12. Decisioni aperte
Coverage per package, strumenti SAST/DAST, scanner container, target carico, dispositivi iOS/Android, matrice versioni OS, periodicità penetration test e gestione vulnerabilità.
