# Sicurezza e operatività

Deny-by-default, privilegi minimi, ruoli separati, bot con identità proprie. TLS fuori localhost; segreti in secret manager; rotazione e revoca. Password Argon2id e JWT brevi. Prima della produzione servono onboarding owner, MFA, revoca sessioni, rate limiting, autorizzazioni endpoint e WebSocket autenticati.

Allegati: limiti dimensione, MIME, antivirus, sandbox e quarantena. Link e mittenti verificati; mai eseguire contenuti ricevuti. Log senza password, token o dati di pagamento. Audit append-only con hash chain e copia esterna WORM; hash chain nel solo DB non protegge da un amministratore DB.

PostgreSQL, Redis, object storage, log, telemetria e backup in UE. Verificare DPA, sub-responsabili, accessi e trasferimenti extra-UE.

Backup frequenti/PITR, copia giornaliera cifrata, seconda copia indipendente in UE, verifica integrità, retention iniziale 90 giorni e restore test documentati.

Segreteria: coda idempotente, prevenzione duplicati, registro non alterabile, approvazione per comunicazioni delicate, impegni economici, dati personali e reclami.

Simulazione minima 14 giorni; rapporto e approvazione finale prima del reale. Monitoraggio intensivo 60 giorni dal go-live. Se risorse insufficienti: ottimizzare, ridurre attività non essenziali, poi proporre upgrade motivato. Nessun aumento automatico né prelievo dal capitale commerciale senza autorizzazione. Notifiche importanti: acquisti da approvare, errori bloccanti, anomalie gravi e problemi di sicurezza.


## Protezione delle operazioni
- Modalità simulazione come default fail-closed; i connettori esterni non devono poter inviare ordini, pagamenti o email reali durante il test.
- Ogni approvazione deve essere monouso, a scadenza, legata a parametri e idempotency key; replay e modifiche dei parametri sono rifiutati.
- Pausa globale e pausa individuale devono bloccare anche i task già accodati, con cancellazione o quarantena sicura.
- Retry limitati con backoff, timeout, circuit breaker e dead-letter queue; evitare invii/ordini duplicati.
- I controlli rischio Controllore sono a livelli: basso prosegue, medio approfondisce, alto blocca; dati essenziali non verificabili sospendono.
- Aggiornamenti e modifiche critiche devono essere testati in ambiente isolato e avere rollback; auto-modifiche critiche non approvate vietate.
- Monitorare coerenza tra approvazioni, ordini, pagamenti, spedizioni, magazzino e contabilità.
- Notifiche push soltanto per acquisti da approvare, errori bloccanti, anomalie gravi e incidenti di sicurezza.
- I log non devono contenere password, token, dati bancari completi o dati di pagamento sensibili.
