# DD-02 — Sicurezza, identità e autorizzazioni

Versione: 0.1
Stato: specifica dettagliata iniziale
Riferimenti: docs/REQUIREMENTS.md, docs/MASTER_DESIGN.md, DD-01.

## 1. Obiettivo
Definire come RESSAI identifica l'Owner, autentica le sessioni, limita i permessi dei dieci bot, autorizza le operazioni, registra le decisioni e reagisce a compromissioni o anomalie.

La sicurezza deve essere applicata dal backend. Un pulsante nascosto o una schermata Flutter non costituiscono un controllo di sicurezza.

## 2. Principi e requisiti

| ID | Requisito | Regola verificabile |
|---|---|---|
| SEC-001 | Deny by default | Ogni permesso non esplicitamente concesso è negato |
| SEC-002 | Identità separate | Owner, ogni bot, API, scheduler, backup e monitoraggio hanno identità distinte |
| SEC-003 | Privilegio minimo | Ogni identità accede solo alle risorse necessarie |
| SEC-004 | Autorizzazione server-side | Ogni comando sensibile è rivalutato dal backend |
| SEC-005 | MFA Owner | Passkey o MFA forte obbligatoria prima della produzione |
| SEC-006 | Sessioni revocabili | Revoca immediata anche per connessioni WebSocket |
| SEC-007 | Approvazioni circoscritte | Un'approvazione è monouso, a scadenza e vincolata ai parametri |
| SEC-008 | Audit | Ogni decisione sensibile registra attore, motivazione, dati vincolanti ed esito |
| SEC-009 | Segreti esterni | Nessuna chiave nel repository, app o log |
| SEC-010 | Protezione replay | Non accettare riutilizzo di nonce, token o approvazioni consumate |
| SEC-011 | Simulazione sicura | Le scritture esterne sono bloccate a livello server e adapter |
| SEC-012 | Recupero controllato | Reset account e ripristino accessi richiedono verifica forte e audit |

## 3. Identità e ruoli

### 3.1 Owner
Unico proprietario operativo del sistema. Può:
- consultare dashboard e dati;
- gestire configurazioni e bot;
- mettere in pausa e riprendere dopo verifica;
- approvare o rifiutare ogni singola richiesta d'acquisto;
- approvare spese tecniche e upgrade;
- autorizzare il passaggio da simulazione a produzione;
- approvare comunicazioni delicate e azioni sensibili;
- gestire dispositivi, sessioni e revoche.

L'Owner non può cancellare o riscrivere l'audit storico tramite normali funzioni applicative.

### 3.2 Identità dei bot
Ogni bot ha un'identità servizio non interattiva, distinta dalle altre. Non può autenticarsi come Owner né generare approvazioni umane.

| Bot | Permessi funzionali consentiti | Divieti essenziali |
|---|---|---|
| Vendite | leggere prodotti pubblicabili; preparare annunci; leggere ordini e tracking autorizzati; proporre prezzi/offerte | approvare acquisti, pagare, superare soglie, pubblicare senza gate |
| Magazzino | leggere prodotti e ordini; registrare eventi verificati; aggiornare giacenze tramite servizi | inventare ricezioni, quantità negative, ignorare discrepanze |
| Contabilità | importare dati read-only; proporre classificazioni; calcolare ledger e capitale | disporre pagamenti, modificare conti, includere movimenti dubbi nel capitale libero |
| Gestore Acquisti | leggere opportunità e capitale; preparare confronti e richieste | approvare al posto dell'Owner, ordinare o pagare |
| Cercatore | interrogare fonti autorizzate e creare opportunità | acquistare, aggirare limiti o usare fonti vietate |
| Controllore | leggere evidenze e produrre valutazioni di rischio | dichiarare verificato ciò che non può verificare, ignorare blocchi |
| Analista | leggere dati validati e produrre scenari | modificare capitale, autorizzare acquisti |
| Fotografo | leggere originali autorizzati e creare versioni derivate | occultare difetti o alterare caratteristiche reali |
| Segreteria | leggere messaggi consentiti, classificare e preparare bozze | inviare comunicazioni soggette ad approvazione senza consenso |
| Controllo Sistema | leggere metriche e salute; applicare pause sicure secondo policy | modifiche irreversibili, aumento costi o cancellazioni senza autorizzazione |

I permessi sono definiti con scope espliciti e verificati per singola risorsa. La tabella è una matrice funzionale, non una concessione automatica di permessi generici.

### 3.3 Identità tecniche
API, dispatcher, scheduler, webhook, backup, osservabilità e secret manager usano identità distinte. I token hanno audience, scadenza, scope e ambiente. Le credenziali non sono condivise tra staging e produzione.

## 4. Autenticazione e sessioni

### 4.1 Scelta approvata
Autenticazione ibrida: un provider specializzato gestisce login, passkey e MFA; RESSAI conserva il controllo interno su ruoli, autorizzazioni, sessioni, dispositivi, revoca e recupero. Il provider non è ancora scelto né collegato.

### 4.2 Requisiti sessione
- MFA/passkey per Owner obbligatoria in produzione.
- Token di accesso breve, obiettivo massimo 15 minuti.
- Refresh token ruotato, memorizzato in storage sicuro del dispositivo e revocabile.
- Refresh token riutilizzato: revoca della famiglia di token e alert di sicurezza.
- Sessioni associate a device_id, session_id, created_at, last_seen_at, expires_at e stato.
- Logout revoca la sessione sul server.
- Cambio credenziali, sospetto compromesso o revoca Owner invalida tutte le sessioni selezionate.
- WebSocket ricontrolla validità sessione durante la connessione e alla riconnessione.
- Nessun token in URL, log o analytics.

### 4.3 Recupero account
Il recupero non deve basarsi soltanto su email o messaggi facilmente compromettibili. Il provider dovrà offrire procedure di recovery con verifica forte, notifiche, periodo di sicurezza ove opportuno e revoca delle sessioni precedenti. Il bootstrap iniziale è temporaneo e va disattivato/ruotato.

## 5. Autorizzazione

Ogni richiesta è valutata rispetto a:
- identità e ruolo;
- scope e risorsa;
- ambiente e modalità operativa;
- stato globale e stato del bot;
- versione della policy;
- rischio e integrità dei dati;
- budget e disponibilità del capitale;
- approvazione richiesta e sua validità;
- capability del connettore.

La decisione è una tra allow, deny, require_approval, quarantine. Ogni decisione non banale registra policy_version e reason_code. In caso di errore del policy engine, timeout o dati mancanti: deny.

## 6. Approvazioni economiche

### 6.1 Contenuto vincolante
Una richiesta di acquisto deve identificare almeno:
- purchase_request_id e versione;
- piattaforma e venditore;
- riferimento prodotto e variante;
- quantità;
- prezzo unitario massimo;
- spedizione, commissioni e oneri noti;
- totale massimo e valuta;
- destinazione e condizioni essenziali;
- fonte e timestamp dell'offerta;
- scadenza della richiesta;
- hash canonico dei parametri;
- importo da riservare e riferimento al calcolo del capitale.

### 6.2 Consenso
1. Il backend mostra all'Owner tutti i parametri e le incertezze.
2. Owner conferma esplicitamente quella richiesta.
3. Il server ricontrolla sessione forte, capitale, scadenza, rischio, versione e hash.
4. In una transazione crea approvazione monouso e riserva capitale.
5. Registra audit e risultato.
6. La richiesta non avvia ordine o pagamento.

### 6.3 Invalidazione
L'approvazione è rifiutata se cambia prezzo, quantità, venditore, piattaforma, spedizione, valuta, prodotto, destinazione o altra condizione sostanziale. È rifiutata se scaduta, revocata, già consumata, se cambia l'hash o se il capitale non è più sufficiente.

Un timeout o esito incerto di un eventuale futuro connettore non libera automaticamente la riserva. Prima occorre riconciliare lo stato.

## 7. Approvazioni non economiche
Richiedono approvazione esplicita, secondo policy:
- comunicazioni delicate o che creano obblighi;
- reclami, rimborsi e contestazioni;
- trattamento/invio di dati personali non previsto;
- modifica coordinate, conti o credenziali;
- upgrade infrastrutturali o aumenti budget;
- passaggio simulazione-produzione;
- azioni irreversibili e modifiche critiche;
- restore che sovrascrive dati correnti.

Ogni approvazione è legata a un oggetto, una versione e un'azione. Non esiste un consenso generale riutilizzabile.

## 8. Pause, blocchi e kill switch

Livelli:
1. pausa singolo task;
2. pausa singolo bot;
3. disabilitazione singolo connettore;
4. pausa globale dei task operativi;
5. blocco di sicurezza, che prevale su ogni ripresa.

La pausa impedisce nuovi task e fa ricontrollare i task già accodati. I task in corso raggiungono un checkpoint sicuro; le chiamate esterne con esito incerto sono riconciliate. La ripresa richiede causa identificata, stato coerente e audit. Il blocco di sicurezza non può essere rimosso da un bot.

## 9. Segreti e credenziali
- Infisical è la soluzione scelta, ma deve essere configurata prima della produzione.
- Segreti distinti per ambiente, servizio e connettore.
- Rotazione e revoca supportate e testate.
- Mai inserire segreti in Flutter, immagini Docker, file versionati, output CI o log.
- I secret mount/file devono avere permessi minimi e non essere inclusi nei backup non cifrati.
- Se un segreto manca, scade o viene revocato, il connettore viene disabilitato.
- Le credenziali di marketplace non possono essere riutilizzate per servizi diversi.

## 10. Minacce e controlli minimi

| Minaccia | Controllo |
|---|---|
| Furto sessione | MFA, token brevi, rotazione refresh, revoca e alert |
| Escalation privilegi | policy server-side, scope, test negative authorization |
| Prompt injection da annunci/email | contenuti esterni trattati come dati non attendibili; tool allowlist |
| Replay approvazione | nonce/idempotency, hash parametri, uso monouso e scadenza |
| Doppia richiesta concorrente | vincoli DB, transazioni e lock |
| Segreto esposto | secret manager, scanning, rotazione e revoca |
| Abuso webhook | firma/autenticazione, timestamp, replay protection e rate limit |
| Allegato malevolo | quarantine, antivirus, sandbox e limiti MIME/dimensione |
| Insider/admin DB | audit esterno WORM, segregazione accessi e verifiche indipendenti |
| Ransomware | backup indipendenti, immutabilità e restore drill |
| Dipendenza provider | scope minimi, export dati e piano uscita |
| Errore configurazione produzione | fail closed, environment binding e gate di rilascio |

## 11. Audit e incidenti
Ogni evento di sicurezza registra actor, action, resource, timestamp, correlation_id, source, policy_version, reason, outcome e riferimenti ai dati necessari. Evitare segreti e dati personali non necessari.

L'audit applicativo è append-only; la hash chain nel solo DB non è sufficiente contro un amministratore DB. Serve copia esterna indipendente, con accesso separato e protezione WORM.

Incidenti: rilevazione, classificazione, contenimento, pausa, conservazione evidenze, valutazione impatto, recupero, riconciliazione, comunicazione all'Owner e post-mortem. Nessun log o audit va cancellato per nascondere un errore.

## 12. Test e criteri di accettazione
- Bot non può invocare endpoint Owner.
- Una sessione revocata perde accesso REST e WebSocket.
- Refresh token riutilizzato comporta revoca della famiglia.
- Ruolo/scope mancanti producono deny.
- Policy engine indisponibile produce deny.
- Approvazione scaduta, consumata o con hash alterato è rifiutata.
- Due approvazioni concorrenti non riservano lo stesso capitale.
- Cambio prezzo invalida l'approvazione.
- Pausa globale blocca task accodati.
- Un blocco di sicurezza prevale sulla riattivazione bot.
- Segreto mancante disabilita il connettore.
- Simulazione non può inviare scritture esterne.
- Ogni decisione critica ha audit verificabile.
- Test di accesso negativo per ogni endpoint sensibile.

## 13. Decisioni aperte
Provider identità, configurazione MFA/passkey, recovery, periodo di sessione definitivo, servizio Infisical, archivio WORM esterno e canale notifiche incidenti. Nessun provider viene selezionato senza confronto costi, DPA, regione UE e piano di uscita.

Stato: specifica iniziale; richiede revisione contro implementazione auth esistente, threat modeling formale e test di sicurezza.
