# DD-21 — Integrazioni esterne e adapter

Versione: 0.1
Stato: specifica iniziale; nessun provider aggiuntivo attivato
Riferimenti: DD-01, DD-02, DD-04, DD-06, DD-13, DD-14, DD-16, DD-19.

## 1. Obiettivo
Definire un modello uniforme per integrare marketplace, banche/open banking, email, corrieri, AI e object storage. Ogni integrazione è disabilitata per default e viene attivata soltanto dopo verifica tecnica, contrattuale, sicurezza e consenso.

## 2. Contratto comune adapter
Ogni adapter espone:
- provider_code e adapter_version;
- environment e account identity;
- capabilities dichiarate;
- scopes e permessi effettivi;
- health/readiness;
- rate limits e quote;
- timeout e retry policy;
- idempotency support;
- webhook signature e replay protection;
- pagination e sync cursor;
- error mapping;
- data classification e retention;
- reconciliation methods;
- kill switch e disable reason.

Un capability non supportata è dichiarata unavailable. Non è simulata come successo.

## 3. Fasi di attivazione
1. Ricerca documentale e termini.
2. Verifica API ufficiale e requisiti account.
3. Valutazione DPA, regione UE, sub-responsabili e accessi.
4. Registrazione capability e scope minimi.
5. Ambiente mock/contract test.
6. Sandbox o read-only.
7. Test sicurezza, rate limit, idempotenza e riconciliazione.
8. Approvazione Owner per collegamento.
9. Abilitazione progressiva per capability.
10. Monitoraggio e possibilità di disabilitazione immediata.

## 4. Marketplace
Vinted, eBay e Subito sono piattaforme iniziali previste, non integrazioni garantite. Per ciascuna verificare accesso API ufficiale, termini, funzioni disponibili, limiti, account eligibility, webhook, sandbox e regole automazione. Nessuno scraping vietato o automazione UI che aggiri protezioni.

Lettura, ricerca, creazione annuncio, modifica, sospensione, ordini, offerte e tracking sono capability separate. Ogni capability resta spenta finché non è stata verificata.

## 5. Open banking
Sola lettura. Verificare licenza/provider, consenso, SCA, DPA, regione, account scope, frequenza refresh, copertura banche, identificativi transazioni e procedure revoca. Nessun pagamento o bonifico. Movimenti importati inizialmente non verificati.

## 6. Email e messaggistica
Provider e dominio aziendale rinviati. Richiedere OAuth/scopes minimi, sandbox, webhook firmati, SPF/DKIM/DMARC per invio, rate limits, bounce handling, provider message ID e metodo di riconciliazione. In simulazione invio reale tecnicamente bloccato.

## 7. Corrieri
Prima fase tracking in lettura. Etichette, prenotazioni e pagamenti non sono inclusi e richiedono approvazione separata. Validare webhook, tracking IDs, status mapping, copertura e retention.

## 8. AI provider
Solo tramite LiteLLM. Verificare modello, regione di trattamento, DPA, subprocessori, retention, training policy, prezzi, tokenization, vision, limiti e fallback. Provider non conforme non entra in allowlist.

## 9. Object storage
Bucket privati in UE, cifratura, IAM, versioning, lifecycle, presigned URL breve, audit accessi, checksum, replica e restore. Nessun link pubblico permanente.

## 10. Webhook e polling
Preferire webhook firmati dove affidabili; polling con cursor e rate limit quando necessario. Deduplicare event ID, verificare timestamp/firma e conservare payload minimizzato. Webhook non autorizza mai azioni riservate all'Owner.

## 11. Riconciliazione
Ogni adapter deve poter verificare esito dopo timeout: consultazione stato, event ID, provider request ID o report. Se non esiste metodo affidabile, l'operazione resta uncertain e richiede intervento; niente retry cieco.

## 12. Matrice decisioni iniziali
| Integrazione | Modalità iniziale | Stato |
|---|---|---|
| Vinted | soltanto API/funzioni ufficiali autorizzate | da verificare |
| eBay | sandbox e API ufficiali | da verificare |
| Subito | funzioni ufficiali solo se disponibili | da verificare |
| Banca | read-only | provider da scegliere |
| Email | rinviata; nessun invio in simulazione | da scegliere |
| Corrieri | tracking read-only | da scegliere |
| AI | LiteLLM, catalogo vuoto | provider da scegliere |
| Storage | privato UE | provider da scegliere |
| Auth | provider MFA/passkey | da scegliere |
| Segreti | Infisical | scelto, da configurare |

## 13. Test e criteri
- Adapter disabilitato per default.
- Scope eccedenti rifiutati.
- Firma webhook non valida rifiutata.
- Replay deduplicato.
- Rate limit rispettato.
- Timeout produce stato incerto e riconciliazione.
- Capability non supportata non viene mostrata come attiva.
- Simulation blocca tutte le scritture reali.
- Credenziali separate per ambiente.
- Regione, DPA e subprocessori documentati prima dei dati reali.
- Kill switch interrompe nuove chiamate.
