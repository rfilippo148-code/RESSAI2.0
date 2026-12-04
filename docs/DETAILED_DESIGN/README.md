# RESSAI — Progettazione dettagliata

Versione: 0.1
Stato: in elaborazione
Riferimenti: docs/REQUIREMENTS.md e docs/MASTER_DESIGN.md.

## Scopo
Questa cartella trasforma le decisioni approvate in specifiche tecniche e funzionali verificabili. Una funzione descritta non è automaticamente implementata né operativa.

## Gerarchia
1. Sicurezza, privacy, autorizzazioni e approvazioni umane.
2. Requisiti approvati in docs/REQUIREMENTS.md.
3. Specifiche dettagliate di questa cartella.
4. Scelte implementative nel codice.

Una modifica ai requisiti approvati deve essere tracciata e confermata, non introdotta implicitamente.

## Piano completo

| ID | Documento | Ambito | Stato |
|---|---|---|---|
| DD-00 | Questo indice | Metodo e piano | In corso |
| DD-01 | 01_SYSTEM_ARCHITECTURE.md | Architettura, componenti, flussi, ambienti e resilienza | Prima versione redatta |
| DD-02 | 02_SECURITY_AND_AUTHORIZATION.md | Identità, ruoli, sessioni, policy, approvazioni, kill switch e minacce | Prima versione redatta |
| DD-03 | 03_DATA_MODEL.md | Entità, relazioni, vincoli, stati, migrazioni e conservazione | Prima versione redatta |
| DD-04 | 04_API_AND_EVENTS.md | REST, WebSocket, payload, errori, versionamento ed eventi | Prima versione redatta |
| DD-05 | 05_ORCHESTRATION_AND_WORKERS.md | Dieci code, scheduler, task, retry, idempotenza e dead-letter | Prima versione redatta |
| DD-06 | 06_AI_AND_COST_CONTROL.md | LiteLLM, routing, provider, privacy, budget e fallback | Prima versione redatta |
| DD-07 | 07_ACCOUNTING_AND_CAPITAL.md | Ledger, movimenti, riserve, capitale libero e report | Prima versione redatta |
| DD-08 | 08_PURCHASES_AND_APPROVALS.md | Opportunità, richieste, approvazioni e riserve | Prima versione redatta |
| DD-09 | 09_FINDER_BOT.md | Fonti, ricerca, deduplica, qualità e ranking | Prima versione redatta |
| DD-10 | 10_CONTROLLER_BOT.md | Verifiche, prove, rischio, blocchi e riesame | Prima versione redatta |
| DD-11 | 11_ANALYST_BOT.md | Costi, scenari, margini, rotazione e confidenza | Prima versione redatta |
| DD-12 | 12_PURCHASE_MANAGER_BOT.md | Confronto, selezione, approvazioni e dashboard | Prima versione redatta |
| DD-13 | 13_WAREHOUSE_BOT.md | Prodotti, ricezione, giacenze e prenotazioni | Prima versione redatta |
| DD-14 | 14_SALES_BOT.md | Annunci, prezzi, offerte, ordini, sincronizzazione e resi | Prima versione redatta |
| DD-15 | 15_PHOTOGRAPHER_BOT.md | Foto, elaborazione, fedeltà, versioni e qualità | Prima versione redatta |
| DD-16 | 16_SECRETARY_BOT.md | Email, messaggi, allegati, quarantena, invio e audit | Prima versione redatta |
| DD-17 | 17_SYSTEM_CONTROL_BOT.md | Monitoraggio, diagnosi, incidenti, recovery e aggiornamenti | Prima versione redatta |
| DD-18 | 18_FLUTTER_APP_UX.md | Navigazione, schermate, stati, accessibilità, cache e notifiche | Prima versione redatta |
| DD-19 | 19_INFRASTRUCTURE_AND_EU_DEPLOYMENT.md | Hosting, reti, segreti, storage, ambienti e costi | Prima versione redatta |
| DD-20 | 20_BACKUP_AND_DISASTER_RECOVERY.md | RPO/RTO, copie, cifratura, restore e prove | Prima versione redatta |
| DD-21 | 21_EXTERNAL_INTEGRATIONS.md | Adapter, capability, sandbox, webhook e policy provider | Prima versione redatta |
| DD-22 | 22_TESTING_AND_QUALITY.md | Unit, integration, contract, security, E2E e device test | Prima versione redatta |
| DD-23 | 23_SIMULATION_AND_RELEASE.md | Simulazione 14 giorni, report, gate G0-G6 e stabilizzazione 60 giorni | Prima versione redatta |\n| DD-24 | 24_TRACEABILITY_AND_GAP_ANALYSIS.md | Tracciabilità requisiti, evidenze codice e gap prioritari | Prima revisione eseguita; gap aperti |\n| DD-25 | 25_DECISION_REGISTER.md | Decisioni approvate, proposte e punti aperti | Registro iniziale |\n| DD-26 | 26_ENGINEERING_CONTRACTS_AND_INVARIANTS.md | Stati, permessi, approvazioni, idempotenza, simulazione e invarianti | Contratti proposti da allineare al codice |\n| DD-27 | 27_END_TO_END_WORKFLOWS.md | Flussi integrati dalla ricerca alla vendita, contabilità e gestione incidenti | Prima versione integrata |\n| DD-28 | 28_CODE_ALIGNMENT_AND_IMPLEMENTATION_BLUEPRINT.md | Confronto API/modelli esistenti e piano tecnico per chiudere i gap | Revisione statica eseguita |\n| DD-29 | 29_BOT_OPERATIONAL_CONTRACTS.md | Input, processi, output, limiti e test dei dieci bot | Prima versione estesa |\n| DD-30 | 30_FLUTTER_SCREEN_SPECIFICATION.md | Schermate, stati UI, approvazioni e test Flutter | Prima versione estesa |\n| DD-31 | 31_SECURITY_THREAT_MODEL.md | Asset, minacce, prompt injection, rischi e controlli | Modello iniziale da validare |\n| DD-32 | 32_OPERATIONS_RUNBOOKS_AND_RELEASE.md | Deployment, pause, backup, budget, recovery e runbook | Prima versione operativa |\n| DD-33 | 33_DATA_DICTIONARY_AND_EVENT_SCHEMAS.md | Formati dati, envelope eventi, comandi, importi e versionamento | Contratti proposti da validare |\n| DD-34 | 34_IMPLEMENTATION_BACKLOG_AND_GATES.md | Backlog P0-P3, criteri di completamento e gate G0-G6 | Prima versione prioritaria |\n| DD-35 | 35_ACCOUNTING_AND_BUDGET_ALGORITHMS.md | Ledger, capitale libero, riserve, budget AI/infrastruttura e riconciliazione | Prima versione tecnica |\n| DD-36 | 36_PURCHASE_APPROVAL_INTEGRITY_AND_MFA_GATE.md | Hash dei parametri approvati, protezione replay e blocco produzione senza MFA | Implementato in parte; MFA reale ancora da integrare |

## Struttura obbligatoria di ogni specifica
Ogni capitolo dovrà contenere:
1. Obiettivo e perimetro.
2. Requisiti funzionali numerati e verificabili.
3. Requisiti non funzionali e vincoli.
4. Attori, ruoli e permessi.
5. Input, output, fonti e qualità dei dati.
6. Flussi normali e casi limite.
7. Stati e transizioni consentite.
8. API, eventi e dipendenze.
9. Errori, timeout, retry, duplicati e riconciliazione.
10. Sicurezza, privacy, audit e conservazione.
11. Metriche, log e allarmi.
12. Casi di test e criteri di accettazione.
13. Decisioni aperte e dipendenze da fornitori.
14. Tracciabilità ai requisiti approvati e allo stato del codice.

## Vincoli da preservare
- Capitale commerciale iniziale: 500 EUR.
- Budget AI condiviso: 30 EUR/mese.
- Budget infrastruttura separato: 20 EUR/mese.
- Nessun aumento o trasferimento dal capitale commerciale senza avviso e autorizzazione esplicita.
- Dati, documenti, foto, log, telemetria e backup nell'UE, inclusi subfornitori e accessi.
- Ogni acquisto reale richiede approvazione umana individuale, vincolata ai parametri esatti.
- Nessun bot può effettuare autonomamente ordini o pagamenti.
- Simulazione di almeno 14 giorni senza effetti esterni reali.
- Go-live solo dopo approvazione finale; monitoraggio intensivo per 60 giorni.
- Nessun acquisto di server o servizi durante la fase iniziale di progettazione.

## Stato generale aggiornato\n\nI capitoli DD-01…DD-23 hanno una prima stesura. DD-24…DD-36 aggiungono tracciabilità, registro decisioni, contratti comuni, flussi end-to-end, allineamento al codice, contratti dei dieci bot, specifica app, threat model, runbook, dizionario dati/eventi, backlog, algoritmi economico-contabili e integrità delle approvazioni. **La progettazione non è ancora validata né completa per l'implementazione**: restano da verificare i contratti contro ogni endpoint, modello, migrazione e test; i capitoli vanno completati con i dettagli specifici mancanti. La presenza dei documenti non implica che i flussi siano implementati o operativi.\n\nProssima fase obbligatoria: revisione capitolo per capitolo, allineamento con codice e migrazioni, test di accettazione, quindi implementazione dei gap P0/P1. I servizi esterni e i costi non vengono attivati in questa fase.\n\n## Stati di completamento
- Progettato: specifica revisionata con flussi, stati, contratti, errori, sicurezza e test.
- Implementato: codice presente e test pertinenti superati.
- Operativo: configurazione, autorizzazione, collaudo nell'ambiente previsto e prova osservabile.
Questi stati non sono intercambiabili.
