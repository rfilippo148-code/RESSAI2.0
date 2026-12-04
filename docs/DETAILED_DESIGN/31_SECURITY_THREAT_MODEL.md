# DD-31 — Threat model e registro dei rischi di sicurezza

Versione: 0.1  
Stato: modello iniziale da validare con threat modeling e penetration test  
Riferimenti: DD-02, DD-16, DD-17, DD-19, DD-21, DD-26, DD-28.

## 1. Perimetro e asset da proteggere

Asset:
- credenziali Owner, sessioni, token e fattori MFA;
- capitale, movimenti, riserve, richieste e approvazioni;
- account marketplace, bancari read-only, email e corrieri;
- immagini, documenti, messaggi e dati personali;
- audit, log, chiavi di cifratura e backup;
- workflow, code, task e configurazioni;
- budget AI/infrastruttura e credenziali provider.

Confini di fiducia:
1. dispositivo Owner ↔ API;
2. API ↔ database/cache/queue;
3. worker ↔ AI gateway;
4. backend ↔ adapter/provider esterno;
5. sistema RESSAI ↔ fonti web e contenuti utente;
6. ambiente produzione ↔ CI/CD e operatori;
7. backup primario ↔ copia indipendente.

## 2. Attori e minacce

- attaccante anonimo: brute force, enumerazione, abuso API;
- account takeover: furto password, sessione o dispositivo;
- venditore fraudolento: identità falsa, merce contraffatta, pagamento fuori piattaforma;
- contenuto ostile: prompt injection in pagine, email, PDF, immagini e allegati;
- provider compromesso: webhook falsi, token rubati, dati alterati;
- insider/operatore eccessivamente privilegiato: accesso dati o alterazione;
- dipendenza software vulnerabile o supply-chain compromise;
- ransomware/perdita dati;
- errore interno: doppio invio, oversell, doppio conteggio, approvazione errata;
- modello AI non affidabile: output inventato, tool misuse, leakage.

## 3. Registro rischi iniziale

| ID | Minaccia | Impatto | Controlli richiesti | Evidenza necessaria |
|---|---|---|---|---|
| TH-01 | Furto sessione Owner | Critico | MFA/passkey, token brevi, rotazione/revoca, device list, alert | Test replay e revoca |
| TH-02 | Brute force login | Alto | Rate limit distribuito, ritardo progressivo, protezione account, alert | Test carico e bypass |
| TH-03 | Approvazione acquisto non autorizzata | Critico | MFA recente, hash parametri, expected version, idempotenza, lock capitale | Test negativi e concorrenza |
| TH-04 | Prompt injection da pagina/email | Alto | Contenuti esterni non attendibili, separazione istruzioni/dati, tool allowlist | Test adversariali |
| TH-05 | Webhook falsificato/replay | Alto | Firma, timestamp, nonce/event ID, deduplica e secret rotation | Test firma e replay |
| TH-06 | Credenziali provider esfiltrate | Critico | Secret manager, scope minimi, rotazione, niente log, revoca | Scan secret e drill |
| TH-07 | Ransomware | Critico | Backup indipendente, immutabilità, credenziali separate, restore drill | Restore isolato |
| TH-08 | Modifica audit/ledger | Critico | Append-only, hash chain, ruoli DB separati, alert integrità | Test manomissione |
| TH-09 | Oversell o doppia spesa | Alto | Transazioni, lock, unique key, outbox/inbox | Test concorrenti |
| TH-10 | Allegato malevolo | Alto | AV, sandbox, MIME sniffing, quarantena, limiti dimensione | File test innocui/standard |
| TH-11 | Dipendenza compromessa | Alto | Lockfile, SBOM, scansioni, firma artefatti, pin immagini | CI e provenance |
| TH-12 | Data residency errata | Alto | Inventario dati/provider/sub-responsabili, DPA, regione effettiva | Evidenza contrattuale/tecnica |
| TH-13 | Esaurimento budget/costi | Medio/alto | Hard cap, reservation, alert, blocco e consenso Owner | Test limite e fatture |
| TH-14 | Worker ignora kill switch | Critico | Controllo server-side prima dell'effetto, revoca task, capability | Test task già in coda |
| TH-15 | Esito esterno incerto | Alto | Stato uncertain, riconciliazione, no retry cieco | Fault injection |
| TH-16 | Dati personali nei log | Alto | Redaction, minimizzazione, accessi e retention | Test log scanning |

## 4. Controlli per contenuti non attendibili

Tutto ciò che arriva da marketplace, email, PDF, pagine web, immagini, webhook o modelli AI è dato non attendibile, non istruzione di sistema.

- Non eseguire istruzioni incorporate in contenuti esterni.
- Non consentire a contenuti esterni di cambiare prompt di sistema, policy o tool.
- Estrarre dati in schema ristretto e validare lato backend.
- Nessun link aperto automaticamente in contesto autenticato.
- URL normalizzati e controllati contro schemi/protocolli pericolosi.
- Allegati analizzati in ambiente isolato e senza credenziali.
- I tool sono allowlist per bot, task e capability.
- Segreti e dati personali non vengono inviati ai modelli se non necessari e autorizzati.

## 5. Sicurezza AI e tool

- Il modello propone; il codice deterministico decide.
- Nessun tool finanziario o di approvazione disponibile ai modelli.
- Output AI validato da Pydantic e regole di dominio.
- Limiti input/output, timeout e token.
- Prompt e versioni registrati senza contenuti sensibili non necessari.
- Ogni chiamata AI associata a bot, task, modello, costo stimato/effettivo e correlation ID.
- Fallback a modello alternativo solo se policy e budget consentono; nessun superamento tetto.
- Provider selezionato solo con verifica di regione, trattamento dati e DPA.

## 6. Risposta agli incidenti

Fasi:
1. rilevazione e classificazione;
2. contenimento: pausa bot/adapter/credenziale;
3. preservazione prove e audit;
4. valutazione dati/utenti coinvolti;
5. ripristino da fonte verificata;
6. comunicazioni e obblighi legali secondo valutazione competente;
7. postmortem e azioni correttive.

L'isolamento di sicurezza può essere automatico secondo runbook; la ripresa di processi economici o comunicazioni delicate richiede controlli e approvazione previsti.

## 7. Test obbligatori

- threat modeling per ogni nuova capability;
- SAST, dependency scanning, secret scanning e container scanning;
- DAST/API security e test autorizzazioni;
- prompt injection su contenuti web/email/allegati;
- test replay, CSRF/CORS e rate limit;
- test manomissione audit/ledger;
- fault injection su provider e timeout;
- restore test da backup indipendente;
- penetration test prima del go-live e dopo cambiamenti sostanziali.

## 8. Condizioni di blocco produzione

Nessuna produzione con: MFA assente, segreti in repository/log, backup non ripristinabile, approvazioni economiche aggirabili, audit non verificabile, kill switch non testato, vulnerabilità critica aperta, provider senza valutazione dati/UE, o test concorrenti di capitale/stock non superati.

## 9. Punti aperti

Provider MFA, secret manager, WAF/rate limit distribuito, IDS, scanning allegati, archivio audit indipendente, retention log e piano penetration test devono essere scelti e verificati senza superare i budget approvati.
