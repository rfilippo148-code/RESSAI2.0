# DD-32 — Runbook operativi, deployment e gestione ambienti

Versione: 0.1  
Stato: procedura proposta; nessuna infrastruttura dichiarata attiva  
Riferimenti: DD-17, DD-19, DD-20, DD-22, DD-23, DD-31.

## 1. Ambienti

- **Local development:** dati sintetici, provider mock, segreti locali non condivisi.
- **CI:** database/cache temporanei, test ripetibili, nessuna credenziale reale.
- **Staging:** configurazione simile alla produzione, dati sintetici o anonimizzati, adapter sandbox/read-only.
- **Production:** soltanto dopo i gate; dati e servizi in UE; accessi minimi; backup indipendente; monitoring.

Ambienti e credenziali sono separati. Non copiare database di produzione su laptop o CI. Le credenziali reali non entrano in immagini container o file .env versionati.

## 2. Pipeline di rilascio

1. Pull request con motivazione, issue/decision ID e impatto.
2. Formattazione, lint, type check e unit test.
3. Test API, database, migrazioni e concorrenza.
4. SAST, dependency/secret/container scan.
5. Build immagine riproducibile e SBOM.
6. Firma/provenance artefatto quando configurata.
7. Deploy staging.
8. Smoke test, contract test e test regressione.
9. Approvazione Owner per rilascio produzione.
10. Deploy progressivo con health check.
11. Verifica metriche e possibilità rollback.
12. Annotazione release, commit, migrazioni e report.

CI verde non equivale a gate go-live: serve anche prova runtime, sicurezza, backup e simulazione.

## 3. Regole di deployment

- Versioni immagine pinning; evitare tag latest.
- Migrazioni eseguite come step esplicito, non all'avvio incontrollato di ogni replica.
- Backup verificato prima di migrazioni distruttive.
- Health/readiness distinti da liveness.
- Worker non consuma task finché database, policy e kill switch non sono disponibili.
- Secret injection runtime e rotazione senza commit.
- Deploy e rollback registrati in audit.
- Feature flag per capability esterne; default OFF.
- Nessun deploy abilita modalità reale.

## 4. Runbook — Pausa globale

Trigger: incidente P1, sospetto compromissione, integrità contabile incerta o comportamento esterno inatteso.

1. Attivare lockdown globale lato backend.
2. Bloccare enqueue e claim di nuovi task.
3. I worker attivi verificano il kill switch prima dell'effetto e interrompono le azioni non ancora iniziate.
4. Disabilitare capability/adapter coinvolti e revocare credenziali se necessario.
5. Conservare log/audit/evidenze.
6. Verificare che non esistano esiti esterni incerti.
7. Notificare Owner con impatto e stato.
8. Non riprendere fino a causa identificata, fix testato e autorizzazione richiesta.

## 5. Runbook — Budget AI vicino/esaurito

1. Verificare usage, reservations e periodo.
2. Controllare chiamate duplicate, timeout e prenotazioni non riconciliate.
3. Ridurre frequenza e attività non essenziali.
4. Preferire modelli più economici solo se qualità/capability soddisfano la policy.
5. Bloccare nuove chiamate se tetto raggiunto.
6. Non aumentare il tetto 30 EUR/mese.
7. Preparare proposta con costo, motivazione e alternative; attendere consenso esplicito.
8. Nessun prelievo automatico dai 500 EUR commerciali.

## 6. Runbook — Infrastruttura insufficiente

1. Rilevare saturazione persistente con metriche e trend.
2. Escludere bug, leak, query lente, retry storm e task non essenziali.
3. Ottimizzare DB, cache, code, scheduling e retention secondo policy.
4. Ridurre attività non essenziali e proteggere funzioni critiche.
5. Se permane insufficienza, preparare proposta con dimensionamento, costo mensile/una tantum, rischio e alternativa.
6. Non superare 20 EUR/mese senza consenso.
7. Non utilizzare il capitale commerciale per coprire spese tecniche senza autorizzazione specifica.

## 7. Runbook — Backup fallito

1. Generare alert P1/P2 secondo età dell'ultimo backup valido.
2. Verificare spazio, credenziali, rete, chiavi e job.
3. Non cancellare backup precedenti per far spazio senza retention policy.
4. Ripetere backup in modo controllato.
5. Verificare checksum e indipendenza destinazione.
6. Se la copia indipendente manca, sospendere deploy rischiosi e valutare lockdown.
7. Ripristinare in ambiente isolato e verificare DB, audit, file e chiavi.
8. Registrare durata, RPO/RTO misurati e anomalie.

## 8. Runbook — Database indisponibile o corrotto

1. Fermare worker e operazioni mutative.
2. Verificare stato DB e storage senza tentare scritture ripetute.
3. Preservare log e snapshot disponibili.
4. Determinare punto di ripristino affidabile e perdita dati potenziale.
5. Ripristinare in ambiente isolato.
6. Verificare migrazioni, vincoli, audit chain, ledger, idempotency records e outbox.
7. Confrontare con eventi esterni per identificare transazioni incerte.
8. Riattivare prima read-only, poi workflow controllati.
9. Richiedere approvazione Owner per ripresa delle funzioni economiche.

## 9. Runbook — Provider esterno incerto

1. Marcare operazione `uncertain`.
2. Non inviare retry cieco.
3. Cercare ID esterno e stato tramite endpoint ufficiale/read-only.
4. Se l'esito non è verificabile, mantenere riserva e aprire intervento.
5. Riconciliare solo con prova affidabile.
6. Ogni decisione è auditata.

## 10. Runbook — Aggiornamento dipendenze

1. Consultare advisory e changelog.
2. Valutare breaking changes e licenze.
3. Aggiornare in branch isolato.
4. Eseguire test unit/integration/security e build.
5. Scansionare SBOM e immagini.
6. Deploy staging e test regressione.
7. Rilascio progressivo e monitoraggio.
8. Rollback o hotfix se metriche peggiorano.

## 11. Runbook — Rilascio applicazione Flutter

1. Verificare API compatibility e versione minima supportata.
2. Eseguire test widget, integration, accessibility e device matrix.
3. Verificare secure storage e gestione sessione.
4. Verificare stati offline/stale e conflitti.
5. Distribuire prima a tester interni.
6. Monitorare crash e API errors.
7. Rollout progressivo e rollback secondo canale store.
8. Non attivare capability server-side solo perché è stata pubblicata una nuova app.

## 12. Calendario operativo

- Ogni giorno in simulazione/go-live intensivo: alert P1/P2, budget, task falliti, capitale, inventario, adapter, backup.
- Settimanale: restore spot-check, accessi e credenziali, costi e dipendenze.
- Mensile: report finanziario, budget tecnici, revisione utenti/ruoli, retention e incidenti.
- Trimestrale: esercitazione disaster recovery e revisione threat model.
- Dopo ogni incidente P1: postmortem e test di regressione.

Frequenze definitive e livelli di severità vanno tarati con dati reali, senza ridurre i requisiti approvati.

## 13. Evidenze da conservare

Release ID/commit, CI run, report test, SBOM, approvazione Owner, migrazioni, backup ID/checksum, restore test, incident timeline, decision log, provider status, cost report e rollback outcome.

## 14. Criteri di accettazione

- Ripristino testato senza alterare produzione.
- Kill switch funziona con task già in coda.
- Budget esaurito blocca nuove chiamate e non cambia tetto.
- Provider timeout non genera doppio effetto.
- Deploy fallito è rollbackabile.
- Staging non accede a credenziali reali.
- Ogni release è tracciata e approvata.
- Nessun runbook può autorizzare acquisti o aumenti di spesa.
