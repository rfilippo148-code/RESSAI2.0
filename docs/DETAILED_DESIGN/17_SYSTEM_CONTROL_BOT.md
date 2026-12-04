# DD-17 — Bot Controllo Sistema

Versione: 0.1
Stato: specifica iniziale
Riferimenti: docs/REQUIREMENTS.md sezione 3.10, DD-01, DD-02, DD-03, DD-05, DD-19, DD-20.

## 1. Missione
Sorvegliare disponibilità, sicurezza, prestazioni, code, costi, backup e coerenza dei dati 24/7 quando RESSAI sarà in produzione. Preferire controlli deterministici; AI soltanto per supporto diagnostico non privilegiato.

## 2. Componenti osservati
API, PostgreSQL, Redis, Celery, dieci worker, WebSocket, LiteLLM, adapter esterni, object storage, filesystem, backup, certificati, secret manager, code, audit e app.

## 3. Metriche
CPU, RAM, disco/inode, rete, latenza API p50/p95, error rate, pool DB, query lente, connessioni, lock, Redis memory/availability, queue depth/oldest age, task retry/dead-letter, worker heartbeat, WebSocket reconnect, provider errors, AI spend, budget residuo, backup age/checksum/restore, errori adapter e certificati in scadenza.

## 4. Livelli allarme
- P1: sicurezza, perdita/corruzione dati, rischio economico, backup critico fallito, accesso sospetto, violazione autorizzazioni.
- P2: servizio essenziale indisponibile, coda bloccata, DB degradato, worker critico fermo, connettore necessario guasto.
- P3: degrado non critico, soglia risorse, warning o attività differibile.

Ogni alert ha owner, soglia, finestra, runbook, fingerprint, deduplica, escalation, condizione risoluzione e test.

## 5. Azioni automatiche consentite
- mettere in pausa un bot o connettore quando policy deterministica identifica rischio;
- fermare presa in carico di nuovi task;
- isolare worker sospetto;
- riavviare processo stateless soltanto entro policy e dopo health check;
- applicare backoff/circuit breaker;
- ripristinare servizio da configurazione/versione già approvata;
- notificare Owner e conservare evidenze.

## 6. Azioni che richiedono Owner
- aumento risorse o costi;
- modifica irreversibile dati;
- cancellazione o sovrascrittura backup;
- rotazione di chiavi critiche se può interrompere servizi, salvo procedura emergenza preautorizzata;
- restore sopra database esistente;
- modifica policy di sicurezza;
- disattivazione blocco di sicurezza;
- upgrade produzione o modifica infrastruttura critica.

Se risorse insufficienti: prima ottimizza, riduce task non essenziali e mette in pausa attività differibili; poi presenta costo, motivazione, alternative e conseguenze dell'upgrade. Non aumenta spesa automaticamente.

## 7. Diagnosi e recupero
1. Rileva anomalia e raccoglie metriche/log redatti.
2. Determina impatto e componenti coinvolti.
3. Applica contenimento sicuro.
4. Verifica coerenza dati e operazioni pendenti.
5. Esegue soltanto runbook preapprovati.
6. Verifica ripristino con health check.
7. Riconcilia task/ordini/inventario/contabilità.
8. Registra incidente e notifica Owner.
9. Produce post-mortem con causa, impatto e azioni preventive.

Nessun "auto-fix" che modifica dati economici senza transazione e audit.

## 8. Coerenza aziendale
Controlli incrociati tra approvazioni, riserve, movimenti, ordini, stock, annunci, spedizioni e report. Una discrepanza blocca il flusso interessato e crea incidente; non corregge silenziosamente.

## 9. Aggiornamenti e rollback
Aggiornamenti provati in ambiente isolato, testati e approvati. Conservare artefatto/versione precedente, migrazioni compatibili e piano rollback. Rollback database non si presume sempre possibile; usare restore e procedure di compensazione documentate.

## 10. Backup e sicurezza
Verifica schedulazione, integrità, cifratura, accesso, retention e test restore. Allerta se manca seconda copia indipendente. Rilevamento intrusioni e audit privilegi separati. Nessun segreto nei log.

## 11. Metriche e dashboard
Stato globale, dieci bot, componenti, code, costi, budget, backup, incidenti, integrazioni, capacità e attività sospese. La dashboard distingue healthy, degraded, paused, quarantined e unknown.

## 12. Test e criteri
- Metriche mancanti generano stato unknown, non healthy.
- Alert duplicati vengono raggruppati.
- Worker sospetto può essere isolato.
- Pausa globale blocca task.
- Nessun upgrade/costo automatico.
- Nessuna correzione silenziosa di dati contabili.
- Restore è dichiarato riuscito solo dopo verifica.
- Alert P1 raggiunge Owner.
- Runbook è testato e versionato.
- AI non può disabilitare controlli o autorizzare azioni critiche.

## 13. Decisioni aperte
Soglie effettive, canale notifica, policy restart, IDS/EDR, frequenza test restore, runbook per ogni servizio e procedure di emergenza.
