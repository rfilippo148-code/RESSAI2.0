# Architettura tecnica RESSAI

## Componenti approvati
- Client Flutter multipiattaforma, tema Light Liquid Glass.
- Backend Python/FastAPI.
- PostgreSQL come fonte di verità.
- Redis + Celery per code, pianificazione e worker asincroni.
- REST API per operazioni e dati; WebSocket per eventi e aggiornamenti live.
- Dieci worker indipendenti, uno per ciascun bot, coordinati da servizi centrali.
- Sistema AI modulare multi-modello con selezione per task, limiti di spesa, fallback e telemetria costi.

## Confini di sicurezza
Il client non è fonte di autorizzazione e non contiene segreti. Ogni azione sensibile viene autorizzata dal backend. I worker non possono inviare ordini, pagamenti o comunicazioni delicate autonomamente. L'approvazione umana è un record esplicito, vincolato a una singola operazione e ai suoi parametri; non è un permesso generale.

## Flusso di acquisto
Cercatore → Controllore → Analista → Gestore Acquisti → confronto interattivo → scelta dell'utente (uno, più prodotti o nessuno) → richiesta di approvazione individuale → approvazione esplicita → eventuale integrazione esterna separata.
La Contabilità pubblica il capitale realmente disponibile, calcolato al netto di riserve, spese previste e acquisti approvati. Il Gestore Acquisti aggiorna il budget in tempo reale. Ogni variazione sostanziale invalida l'approvazione precedente.

## Flusso vendita
Vendite coordina annunci su Vinted, eBay e Subito, ordini e tracking dove consentito. La vendita confermata aggiorna Magazzino e attiva la sincronizzazione/sospensione degli altri annunci solo dove API e policy lo permettono. La preparazione fisica e la consegna restano all'utente. Offerte automatiche sono limitate a margini e soglie configurati. Resi/rimborsi/contestazioni richiedono approvazione finale umana.

## Magazzino e contabilità
Magazzino parte senza ubicazioni fisiche; ricezione automatica con conferma dell'utente e pulsante per segnalare problemi. Contabilità usa fonti bancarie esclusivamente in sola lettura e documenti, ignora movimenti personali/estranei, calcola ricavi/costi/utile/liquidità/capitale investito e produce dashboard live e report mensile.

## Segreteria e messaggistica
La coda usa chiavi di idempotenza e deduplicazione. Gli invii sono separati in bozze, in attesa di approvazione, approvati, inviati, falliti o in quarantena. Antivirus/sandbox, controlli link e mittenti, audit append-only e regole di approvazione impediscono invii non autorizzati.

## Dati, backup e resilienza
PostgreSQL è fonte di verità; Redis non è archivio definitivo. I dati e i backup restano nell'UE. Backup frequenti del DB, backup completo giornaliero, copia indipendente cifrata, controlli integrità, prove di restore e riconciliazione. Retention backup 90 giorni. Aggiornamenti testati in ambiente isolato e rollback. Circuit breaker, retry limitati, timeout, dead-letter queue e pausa sicura.

## Finanza
AI: 30 EUR/mese; infrastruttura: 20 EUR/mese; capitale commerciale: 500 EUR, separato. Nessun aumento, trasferimento o acquisto senza approvazione. Quando il budget AI si esaurisce si ottimizza e si riducono attività, senza sforare.

## Avvio
Tutti i dieci bot vengono predisposti per la simulazione di almeno 14 giorni, con integrazioni abilitate progressivamente e nessuna azione reale. Rapporto finale e approvazione esplicita prima del go-live. Monitoraggio intensivo 60 giorni e poi continuo.


## Dashboard, autenticazione e sicurezza operativa
La dashboard è interattiva e completa: capitale/utile/andamento, bot e avvisi, magazzino/vendite, acquisti in approvazione, grafici e confronto opportunità con aggiornamenti realtime. La personalizzazione è controllata: pannelli configurabili, ma informazioni importanti sempre accessibili. L'autenticazione è ibrida: servizio specializzato per login/passkey/2FA, mentre RESSAI gestisce autorizzazioni, ruoli, sessioni, dispositivi, revoca sospetti e recupero protetto.

## Fotografia e pubblicazione
Il Fotografo prepara 5–7 immagini realistiche, archivia originali/intermedie/finali per prodotto e piattaforma, distingue le immagini generate con AI e si ferma se la qualità o la fedeltà non sono garantite. Magazzino prepara l'articolo dopo la ricezione, ma la pubblicazione resta approvata dall'utente.

## Segreteria
Email ordinarie autonome; comunicazioni delicate approvate. Ricevute e fatture sono organizzate e inviate alla Contabilità; tracking coordinato con Vendite e Magazzino. Mai modificare coordinate bancarie sulla base di email. Antivirus, quarantena, verifica link/mittenti, idempotenza, audit e permessi minimi sono obbligatori.

## Osservabilità e segreti
Stack scelto: Grafana + Prometheus + Loki per metriche, log e dashboard; Infisical per segreti, rotazione, revoca e audit. Ogni provider e ogni copia dati deve rispettare la residenza UE.


## Documento di progettazione generale

Per la progettazione end-to-end consolidata — inclusi flussi completi dei dieci bot, modello dati, stati, autorizzazioni, integrazioni, costi, sicurezza, backup, test e gate di rilascio — fare riferimento a [MASTER_DESIGN.md](MASTER_DESIGN.md). In caso di differenza, la baseline funzionale approvata in [REQUIREMENTS.md](REQUIREMENTS.md) e le regole inderogabili di sicurezza prevalgono su ogni dettaglio implementativo.
