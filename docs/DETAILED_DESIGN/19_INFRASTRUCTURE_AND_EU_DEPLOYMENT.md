# DD-19 — Infrastruttura, ambienti e deployment UE

Versione: 0.1
Stato: specifica iniziale, nessun provider selezionato
Riferimenti: docs/REQUIREMENTS.md, docs/MASTER_DESIGN.md, DD-01, DD-02, DD-17, DD-20.

## 1. Obiettivo
Definire requisiti per hosting e deployment senza acquistare o attivare servizi durante la progettazione. Il costo infrastruttura iniziale pianificato è 20 EUR/mese, separato dal budget AI di 30 EUR/mese. Il capitale commerciale di 500 EUR non finanzia automaticamente i costi tecnici.

## 2. Requisiti provider
- Regione UE per compute, database, storage, backup, log e telemetria.
- DPA, subprocessori, support access e trasferimenti verificati.
- TLS, firewall, private networking e IAM.
- Prezzo prevedibile, limiti e alert di spesa.
- Backup e export dati.
- API/automazione infrastruttura documentata.
- Possibilità di uscita e migrazione.
- Nessun piano oltre budget senza approvazione.

## 3. Ambienti
- Local: sviluppo con dati sintetici.
- CI: servizi effimeri, nessun segreto reale.
- Simulation: ambiente controllato, letture esterne consentite solo se autorizzate, scritture reali bloccate.
- Staging: dati non produttivi e sandbox provider.
- Production: attivabile solo dopo gate G0-G5 e approvazione Owner.

Ogni ambiente ha rete, database, secret scope, bucket e credenziali separati. Staging non può raggiungere credenziali produzione.

## 4. Topologia logica
Reverse proxy/TLS -> API FastAPI -> PostgreSQL, Redis/Celery, worker isolati. LiteLLM e adapter escono verso allowlist provider. Object storage privato UE. Prometheus/Grafana/Loki e Infisical su rete amministrativa privata. Backup in destinazione indipendente UE.

La topologia fisica e il numero di VM/container dipenderanno da costi e test; non si presume che dieci worker significhino dieci server.

## 5. Sicurezza rete
- Database e Redis senza porte pubbliche.
- Worker senza ingress pubblico.
- Admin/metrics solo rete privata o loopback.
- TLS tra client e API; cifratura service-to-service ove necessario.
- Egress allowlist quando possibile.
- Firewall deny-by-default.
- Accesso amministrativo MFA e audit.
- Nessun pannello di monitoraggio esposto anonimamente.

## 6. Container e supply chain
- Immagini pinning versione/digest; no latest.
- Utente non-root.
- Filesystem read-only ove possibile.
- Capabilities Linux minime.
- Healthcheck e resource limits.
- SBOM, dependency scanning, image scanning e secret scanning.
- Build riproducibili e artefatti firmati dove praticabile.
- Aggiornamenti provati in CI/staging prima di production.

## 7. Segreti
Infisical scelto ma non collegato. Segreti distinti per ambiente e servizio. Bootstrap iniziale fuori repository. Rotazione, revoca e recovery testati. Nessun .env reale committato.

## 8. Dimensionamento e costi
Prima della scelta provider eseguire benchmark con carico simulato. Misurare CPU/RAM, DB, storage, traffico, log, backup, egress e costi AI. Ottimizzare e ridurre task non essenziali prima di proporre upgrade. Ogni proposta riporta costo una tantum/mensile, motivazione e alternative; serve consenso esplicito.

## 9. Deployment
- Pipeline CI: lint, type check, unit, integration, security scan, migrations test.
- Artefatto immutabile promosso tra ambienti.
- Migrazioni backward-compatible e backup prima di cambiamenti distruttivi.
- Canary/rolling deploy quando supportato.
- Health check e rollback app.
- Riconciliazione post-deploy.
- Nessuna attivazione automatica di capability esterne al deploy.

## 10. Residenza e privacy
Verificare regione di ogni servizio, supporto, telemetria, backup, AI, email, push e subprocessori. La sola localizzazione VM non dimostra residenza UE completa. Conservare evidenze contrattuali e configurazioni.

## 11. Test e criteri
- Nessuna porta DB/Redis pubblica.
- Staging non accede a produzione.
- Segreti assenti dal repo e dagli artefatti.
- Tutti i servizi hanno healthcheck e limiti.
- Costi misurati compatibili con tetto oppure upgrade sottoposto a consenso.
- Restore e export dati documentati.
- Monitoraggio non accessibile pubblicamente.
- Deploy non attiva connettori reali.

## 12. Decisioni aperte
Cloud provider, regione, piano, topologia, database managed/self-hosted, storage, Infisical hosting, egress, dominio/TLS, costi backup e capacità target.
