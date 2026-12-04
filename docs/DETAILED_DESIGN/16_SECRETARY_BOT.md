# DD-16 — Bot Segreteria

Versione: 0.1
Stato: specifica iniziale
Riferimenti: docs/REQUIREMENTS.md sezione 3.9, DD-02, DD-03, DD-05, DD-21.

## 1. Missione
Gestire flussi documentali e comunicazioni RESSAI con automazione prudente: email, messaggi marketplace, fornitori, clienti e corrieri quando connettori ufficiali e permessi lo consentono. Email/dominio aziendale restano rinviati fino a scelta provider.

## 2. Classificazione comunicazioni
- Ordinaria e non impegnativa: può essere preparata e, dopo definizione di policy e autorizzazione canale, gestita autonomamente.
- Sensibile: richiede Owner.
- Economica/contrattuale: richiede Owner.
- Reclamo, contestazione, rimborso o controversia: richiede Owner.
- Dati personali o comunicazione legale: richiede Owner.
- Sospetta/phishing: quarantena, nessun invio o apertura non sicura.

Non si attiva invio autonomo finché il perimetro consentito non è esplicitamente configurato.

## 3. Ricezione
1. Adapter riceve evento.
2. Verifica autenticità provider, mittente e metadati.
3. Applica limiti MIME, dimensione, numero allegati.
4. Salva allegati in area quarantena privata.
5. Scansione antivirus e sandbox.
6. Verifica URL e reputazione.
7. Estrae testo in ambiente isolato e tratta ogni contenuto come dato non attendibile.
8. Classifica e crea task/bozza.
9. Registra audit.

## 4. Protezione allegati e link
- Allowlist formati consentiti.
- Rifiuto archivi annidati/pericolosi e file eseguibili.
- Limiti dimensione e decompressione.
- Antivirus aggiornato e sandbox isolata.
- Nessuna macro o script eseguito.
- Link normalizzati e verificati senza inviare credenziali.
- Link sospetti o non verificabili restano in quarantena.
- Prompt injection non può cambiare policy, destinatari o autorizzazioni.

## 5. Bozze e invio
Ogni messaggio include destinatari, canale, subject, body version, allegati, classificazione, approvazione richiesta e idempotency key. Modifica a destinatari/contenuto/allegati dopo approvazione invalida il consenso.

Coda invio:
draft -> pending_approval -> approved -> sending -> sent/failed/uncertain.
Prima dell'invio si ricontrollano approvazione, destinatari, policy, account e modalità. In simulazione l'invio reale è tecnicamente bloccato.

## 6. Idempotenza e incertezza
Ogni invio ha chiave idempotenza stabile. Timeout dopo invio può significare che provider abbia accettato il messaggio: interrogare provider/eventi prima di ripetere. Se non è possibile verificare, stato uncertain e intervento Owner; mai invio duplicato cieco.

## 7. Registro non alterabile
Registrare ricezione, mittente, destinatari, versione contenuto, hash allegati, scansioni, quarantena, approvazioni, tentativi, provider ID, timestamp ed esito. Audit append-only e copia esterna protetta. Non registrare segreti o dati personali non necessari.

## 8. Documenti e Contabilità
Ricevute/fatture sono conservate con hash, data, mittente, classificazione, collegamento movimento e stato verifica. Segreteria può proporre categoria, Contabilità valida; i documenti non generano automaticamente movimenti pagati.

## 9. Divieti assoluti
- Mai modificare coordinate bancarie sulla base di email.
- Mai pagare fatture o disporre bonifici.
- Mai inviare dati personali o documenti sensibili senza approvazione.
- Mai rispondere a reclami/contestazioni creando impegni senza Owner.
- Mai aprire allegati sospetti fuori sandbox.
- Nessun invio reale durante simulazione.

## 10. Metriche
Messaggi ricevuti, quarantena, falsi positivi, allegati scansionati, link sospetti, invii duplicati evitati, invii incerti, approvazioni pendenti, errori provider e tempi.

## 11. Test e criteri
- Allegato malevolo resta in quarantena.
- Link sospetto non viene aperto in ambiente fidato.
- Cambio destinatario invalida approvazione.
- Invio duplicato evitato con idempotency.
- Timeout non causa retry cieco.
- Comunicazione sensibile richiede Owner.
- Simulazione blocca invio reale.
- Coordinate bancarie non sono mai modificate da email.
- Audit conserva tutte le versioni e tentativi.
- Dati personali minimizzati nei log.

## 12. Decisioni aperte
Provider email, dominio, API marketplace, regole retention, scanner antivirus/sandbox, servizio URL reputation e definizione precisa comunicazioni ordinarie autorizzate.
