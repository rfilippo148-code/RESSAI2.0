# RESSAI — Intelligent Business Automation System

Fondazione tecnica iniziale; non pronta per produzione o transazioni reali.

Stack: Flutter, FastAPI, PostgreSQL, Redis, REST. WebSocket, worker e integrazioni sono da completare.

## Regole vincolanti
- Dieci bot predisposti, inizialmente inattivi.
- Simulazione obbligatoria di almeno 14 giorni; nessuna operazione reale durante la simulazione.
- Ogni singolo acquisto richiede approvazione umana esplicita, specifica e non riutilizzabile.
- Budget separati: AI 30 EUR/mese; infrastruttura 20 EUR/mese. Nessun aumento automatico.
- Capitale commerciale iniziale 500 EUR, separato dai costi tecnici; disponibilità al netto di riserve, spese previste e impegni approvati.
- Risorse insufficienti: ottimizzare, ridurre attività non essenziali, poi chiedere autorizzazione per upgrade.
- Dati, documenti, immagini, log e backup nell'UE; verificare subfornitori e trasferimenti.
- Backup cifrati, indipendenti, retention iniziale 90 giorni e restore test.
- Audit append-only, controlli allegati/link/mittenti e quarantena.
- Nessun acquisto, pagamento, ordine, email o pubblicazione esterna automatica in questa fondazione.

Bot: Vendite, Magazzino, Contabilità, Gestore Acquisti, Cercatore, Controllore, Analista, Fotografo, Segreteria, Controllo Sistema.

Documentazione: docs/ARCHITECTURE.md, docs/OPERATIONS.md, docs/DEVELOPMENT.md.
Non committare segreti. Prima del go-live servono autenticazione/MFA, autorizzazioni, migrazioni verificate, worker, WebSocket, provider AI, integrazioni, backup e test end-to-end.
