# DD-25 — Registro decisioni, assunzioni e punti da confermare

Versione: 0.1  
Stato: registro iniziale  
Riferimenti: `docs/REQUIREMENTS.md`, `docs/MASTER_DESIGN.md`, DD-01…DD-24.

## 1. Scopo

Questo registro impedisce che una scelta tecnica provvisoria diventi una decisione dell'Owner senza consenso. Le decisioni approvate sono vincoli; le proposte tecniche sono ipotesi da validare; i dettagli non ancora noti restano aperti.

## 2. Decisioni già approvate dall'Owner

| ID | Decisione | Valore approvato | Regola |
|---|---|---|---|
| DEC-001 | Capitale commerciale iniziale | 500 EUR | Separato dai costi tecnici |
| DEC-002 | Budget AI | 30 EUR/mese condivisi dai dieci bot | Non superabile senza autorizzazione esplicita |
| DEC-003 | Budget infrastruttura | 20 EUR/mese, separato | Nessun aumento automatico |
| DEC-004 | Spese tecniche | Avviso preventivo e autorizzazione | Nessun prelievo automatico dal capitale commerciale |
| DEC-005 | Acquisti merce | Approvazione umana per ogni singolo prodotto/acquisto | Sempre, anche dopo go-live |
| DEC-006 | Architettura | Flutter, FastAPI, PostgreSQL, Redis, Celery | REST + WebSocket |
| DEC-007 | AI | Architettura multi-modello con LiteLLM centrale | Nessun bot contatta direttamente i provider |
| DEC-008 | UI | Apple Liquid Glass, tema chiaro iniziale | Leggibilità e sobrietà prevalgono sugli effetti |
| DEC-009 | Bot | Dieci bot specializzati | Avvio della simulazione insieme |
| DEC-010 | Cercatore | Italia/Europa, singoli prodotti all'inizio | Lotti/stock in fase successiva |
| DEC-011 | Premium | Solo con capitale libero verificato | La ricerca ordinaria continua anche senza capitale |
| DEC-012 | Magazzino | Nessuna ubicazione fisica iniziale | Conferma utente per ricezione e segnalazione problemi |
| DEC-013 | Contabilità | Fonti bancarie in sola lettura | Escludere movimenti personali/ambigui |
| DEC-014 | Segreteria | Coda idempotente, registro non alterabile, scansione e quarantena | Approvazione per comunicazioni delicate |
| DEC-015 | Dati | Dati, foto, documenti, log, telemetria e backup nell'UE | Verificare anche sub-responsabili e accessi |
| DEC-016 | Backup | Copie frequenti DB, backup completo giornaliero e seconda copia indipendente | Preferenza Scaleway UE, da validare |
| DEC-017 | Retention backup | 90 giorni come impostazione iniziale | Documenti fiscali/amministrativi secondo legge |
| DEC-018 | Capacità server | Ottimizzare e ridurre attività non essenziali prima di proporre upgrade | Nessun aumento senza consenso |
| DEC-019 | Simulazione | Minimo 14 giorni, tutti i bot insieme | Nessun ordine, pagamento o email reale |
| DEC-020 | Go-live | Approvazione finale esplicita | 60 giorni di monitoraggio intensivo |

## 3. Decisioni tecniche provvisorie già scritte nei documenti

Queste non vanno considerate scelte irrevocabili dell'Owner:

| ID | Proposta | Stato | Condizione per conferma |
|---|---|---|---|
| PROP-001 | Scaleway come seconda copia backup UE | Preferenza, non acquisto | Confronto costi, regioni, DPA, accessi e restore |
| PROP-002 | RPO/RTO iniziali proposti nel DD-20 | Da testare | Prova di ripristino e valutazione impatto |
| PROP-003 | TTL standard richieste d'acquisto 24 ore nel codice | Implementazione presente da verificare | Allineare con requisiti e scadenza offerte; rendere configurabile |
| PROP-004 | Budget tecnico impostato nel seed | Da verificare | Test configurazione, autorizzazioni e divieto di aumento |
| PROP-005 | Profili AI con regione `eu` | Scaffold presente | Verificare regione effettiva del trattamento, DPA e subprocessori |
| PROP-006 | Dashboard e componenti Liquid Glass | Implementazione parziale | Test accessibilità, leggibilità, device e performance |

## 4. Decisioni aperte che richiedono dati o scelta dell'Owner

| ID | Tema | Cosa manca | Blocco se non deciso |
|---|---|---|---|
| OPEN-001 | MFA e metodo di recupero | Fattore, recovery codes, gestione perdita dispositivo | Approvazioni sensibili non attivabili |
| OPEN-002 | Ruoli futuri | Se e quando esistono collaboratori/operatori | Nessun ruolo aggiuntivo deve essere inventato |
| OPEN-003 | Soglie Analista | Margine netto minimo, ROI, giorni di rotazione e rischio | Nessun ranking economico definitivo |
| OPEN-004 | Riserve contabili | Importi/formule fiscale, sicurezza e crescita | Capitale libero prudenziale/non verificato |
| OPEN-005 | Freschezza dati | TTL per saldo, prezzo, disponibilità e controlli venditore | Bloccare se i dati sono scaduti |
| OPEN-006 | Durata autorizzazione acquisto | Scadenza per fonte/prodotto e comportamento alla variazione | Nuova approvazione se scaduta o modificata |
| OPEN-007 | Marketplace | Capability realmente consentite per Vinted, eBay e Subito | Adapter disabilitato finché non verificato |
| OPEN-008 | Open banking | Provider, licenza, paese, read-only, DPA e costi | Nessun collegamento bancario |
| OPEN-009 | Email | Provider, dominio, mailbox, retention e DPA | Nessun invio o ricezione automatica |
| OPEN-010 | Corrieri | Provider, tariffe, tracking e API | Nessuna etichetta o prenotazione reale |
| OPEN-011 | AI provider/modelli | Prezzi, capacità, regioni, DPA, subprocessori e retention | Nessun dato reale/sensibile inviato |
| OPEN-012 | Hosting e database | Provider, regioni, backup, SLA, supporto e costo | Nessun deploy di produzione |
| OPEN-013 | Object storage | Provider UE, cifratura, lifecycle, versioning | Nessun archivio reale di foto/documenti |
| OPEN-014 | Retention legale | Tipi documentali e termini applicabili | Da validare con commercialista/consulente |
| OPEN-015 | FX | Se/quando supportare valute diverse da EUR | Fino ad allora flussi non-EUR sospesi |
| OPEN-016 | Canali notifiche | Push/email/in-app e priorità | Solo canali già testati |
| OPEN-017 | Dispositivi | Versioni minime iOS/Android e supporto desktop | Matrice device da fissare prima del rilascio |
| OPEN-018 | Localizzazione | Lingue oltre italiano e formati valuta/data | Italiano come baseline |
| OPEN-019 | Soglie monitoraggio | CPU, memoria, storage, latenza e code | Alert iniziali provvisori fino a baseline misurata |
| OPEN-020 | RPO/RTO finali | Impatto operativo e prova reale | Nessuna promessa di continuità prima dei test |

## 5. Regole per modificare una decisione

1. Ogni modifica deve indicare ID, motivazione, impatto su costi, sicurezza, privacy, codice e documenti.
2. Una decisione approvata non viene sovrascritta silenziosamente: si aggiunge una nuova versione con data e autore.
3. Le proposte tecniche non autorizzano acquisti, abbonamenti, creazione account o trasferimenti dati.
4. Se due documenti sono in conflitto, prevalgono sicurezza e requisiti approvati; il conflitto viene registrato e risolto prima dell'implementazione.
5. Nessun provider viene selezionato solo perché è citato come esempio o preferenza.
6. Nessun aumento dei tetti mensili di 30 EUR AI o 20 EUR infrastruttura senza consenso esplicito.
7. La modalità reale rimane disabilitata fino al completamento dei gate e all'approvazione finale.

## 6. Revisione

Il registro va aggiornato a ogni decisione esplicita e prima di qualsiasi acquisto/attivazione di servizi. Gli ID non vanno riutilizzati.
