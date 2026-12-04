# Sicurezza e operatività

Deny-by-default, privilegi minimi, ruoli separati, bot con identità proprie. TLS fuori localhost; segreti in secret manager; rotazione e revoca. Password Argon2id e JWT brevi. Prima della produzione servono onboarding owner, MFA, revoca sessioni, rate limiting, autorizzazioni endpoint e WebSocket autenticati.

Allegati: limiti dimensione, MIME, antivirus, sandbox e quarantena. Link e mittenti verificati; mai eseguire contenuti ricevuti. Log senza password, token o dati di pagamento. Audit append-only con hash chain e copia esterna WORM; hash chain nel solo DB non protegge da un amministratore DB.

PostgreSQL, Redis, object storage, log, telemetria e backup in UE. Verificare DPA, sub-responsabili, accessi e trasferimenti extra-UE.

Backup frequenti/PITR, copia giornaliera cifrata, seconda copia indipendente in UE, verifica integrità, retention iniziale 90 giorni e restore test documentati.

Segreteria: coda idempotente, prevenzione duplicati, registro non alterabile, approvazione per comunicazioni delicate, impegni economici, dati personali e reclami.

Simulazione minima 14 giorni; rapporto e approvazione finale prima del reale. Monitoraggio intensivo 60 giorni dal go-live. Se risorse insufficienti: ottimizzare, ridurre attività non essenziali, poi proporre upgrade motivato. Nessun aumento automatico né prelievo dal capitale commerciale senza autorizzazione. Notifiche importanti: acquisti da approvare, errori bloccanti, anomalie gravi e problemi di sicurezza.
