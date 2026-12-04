# DD-23 — Simulazione, gate di rilascio e gestione post go-live

Versione: 0.1
Stato: specifica iniziale
Riferimenti: docs/REQUIREMENTS.md sezione 6, docs/MASTER_DESIGN.md, DD-19, DD-20, DD-22.

## 1. Obiettivo
Definire il percorso controllato dalla progettazione alla produzione, preservando la regola che nessuna attività reale parte senza test, verifiche e approvazione finale dell'Owner.

## 2. Gate G0-G6

### G0 — Progetto
- requisiti approvati e tracciati;
- specifiche bot, app, backend, sicurezza e integrazioni revisionate;
- rischi, dipendenze e decisioni aperte elencati;
- nessuna contraddizione sui limiti economici o approvazioni.

### G1 — Codice
- backend e Flutter implementati per il perimetro concordato;
- unit/integration/contract/security test verdi;
- nessuna azione esterna invocabile accidentalmente;
- migrazioni e rollback documentati;
- audit e idempotenza verificati.

### G2 — Infrastruttura
- hosting e servizi UE verificati contrattualmente;
- TLS, firewall, secret manager e accessi minimi;
- backup indipendenti e restore test;
- monitoraggio, alert e runbook;
- costi dentro limiti autorizzati.

### G3 — Connettori
- uno per volta;
- termini e API ufficiali verificati;
- sandbox/read-only prima di capability di scrittura;
- scope minimi;
- webhook, idempotenza, rate limit e riconciliazione testati;
- approvazione Owner per ogni capability abilitata.

### G4 — Simulazione
- tutti e dieci i bot avviati insieme in ambiente Simulation;
- durata minima 14 giorni consecutivi reali;
- nessun ordine, pagamento, pubblicazione, invio email o altra scrittura reale;
- integrazioni abilitate progressivamente solo per lettura/sandbox;
- report giornaliero e finale;
- errori critici azzerano o sospendono il periodo secondo severità; dopo correzione si ripete la finestra richiesta;
- prolungare se emergono anomalie o dati insufficienti.

### G5 — Go-live
- checklist G0-G4 superata;
- backup/restore e incident response provati;
- rischi residui documentati;
- provider, costi e DPA approvati;
- capability produzione elencate una per una;
- approvazione finale esplicita Owner.
Il passaggio non abilita automaticamente tutte le capability. Acquisti sempre individualmente approvati.

### G6 — Stabilizzazione
- monitoraggio intensivo per 60 giorni;
- review giornaliera iniziale e riepiloghi periodici;
- controllo costi, errori, vendite, stock, capitale e incidenti;
- dopo 60 giorni passaggio a monitoraggio continuo ordinario, se criteri rispettati.

## 3. Modalità Simulation
La modalità è configurata server-side. Gli adapter di scrittura devono rifiutare tecnicamente richieste reali, anche se invocate manualmente o da bug. Mock/sandbox non devono condividere credenziali produzione. L'interfaccia mostra sempre Simulation e gli effetti simulati.

## 4. Report simulazione
Contiene:
- giorni/ore effettivi e interruzioni;
- task per bot, completati/falliti/retry/dead-letter;
- flussi end-to-end provati;
- coerenza capitale, riserve e budget;
- errori e incidenti;
- qualità dati e opportunità;
- costi AI e infrastruttura;
- test sicurezza e pause;
- backup e restore;
- integrazioni e capability;
- problemi aperti, severità e raccomandazioni;
- esito: superata, da prolungare, fallita.

Nessun report può auto-approvare G5.

## 5. Checklist go-live
- Owner MFA/passkey e recovery testati.
- Segreti produzione distinti e rotazione verificata.
- Dati e servizi UE documentati.
- Backup seconda copia e restore provato.
- Alert P1 consegnati e runbook.
- Kill switch testato.
- Tutti i bot con policy version approvata.
- API/marketplace solo capability autorizzate.
- Budget AI 30 EUR/mese e infrastruttura 20 EUR/mese rispettati.
- Nessun trasferimento automatico dal capitale commerciale.
- Acquisti richiedono approvazione individuale.
- Nessun ordine/pagamento automatico.
- App iPhone installata e testata su dispositivo reale.
- Rischi residui accettati dall'Owner.

## 6. Stop conditions
Stop/rollback o sospensione se: violazione sicurezza, capitale incoerente, vendita doppia, perdita dati, invio non autorizzato, costo oltre limite, backup non disponibile, connettore non conforme, bug critico, audit incompleto o incapacità di riconciliare operazioni incerte.

## 7. Post go-live
Durante 60 giorni monitorare quotidianamente salute, costi, budget, task, errori, sicurezza, backup, capitale, inventario, marketplace e interventi richiesti. Ogni incidente P1 sospende il flusso coinvolto e può richiedere pausa globale.

## 8. Test e criteri di accettazione
- Simulation non produce scritture esterne anche con chiamata diretta all'adapter.
- 14 giorni misurati da log affidabili e continui.
- Report include errori e prove, non solo riepilogo positivo.
- G5 richiede approvazione Owner esplicita.
- Capability abilitate singolarmente.
- Acquisto sempre approvato individualmente anche dopo go-live.
- 60 giorni di stabilizzazione tracciati.
- Stop conditions attivano pausa e audit.

## 9. Decisioni aperte
Regole di reset periodo simulazione, calendario review, soglie P1/P2, canale notifica, elenco capability iniziali e criteri per concludere stabilizzazione.
