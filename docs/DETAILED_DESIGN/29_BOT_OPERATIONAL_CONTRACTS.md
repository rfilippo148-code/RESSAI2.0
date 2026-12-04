# DD-29 — Contratti operativi dei dieci bot

Versione: 0.1  
Stato: specifica funzionale estesa; da tradurre in codice e test  
Riferimenti: DD-09…DD-17, DD-26…DD-28.

## 1. Contratto comune obbligatorio

Ogni bot riceve un envelope con: `task_id`, `correlation_id`, `bot_code`, `schema_version`, `created_at`, `deadline_at`, `policy_version`, `simulation_mode`, `idempotency_key`, identità del chiamante e riferimenti ai dati. Il payload è validato con schema tipizzato; input sconosciuti o non validi vengono rifiutati.

Ogni risposta contiene: stato, output strutturato, riferimenti alle evidenze, confidenza/limiti, warning, motivazione, timestamp, versione modello/policy quando rilevante e riferimenti audit. Nessun bot scrive direttamente nel database di un altro dominio: usa servizi di dominio e comandi autorizzati.

Gli output AI sono suggerimenti non attendibili fino a validazione deterministica. I bot non possono:
- approvare acquisti o modificare budget;
- autorizzare pagamenti, ordini o invii;
- modificare policy o soglie;
- eliminare audit o riscrivere ledger;
- dichiarare verificato un dato privo di prova;
- superare pause, kill switch o permessi.

## 2. Bot Cercatore

**Input:** categorie e attributi prodotto autorizzati, area geografica Italia/Europa, fonti consentite, budget operativo e limiti di frequenza.

**Processo:**
1. pianifica query per categoria e fonte;
2. rispetta rate limit e termini della fonte;
3. acquisisce osservazione con URL, timestamp, prezzo/valuta, disponibilità e dati venditore disponibili;
4. normalizza prodotto e variante senza fondere oggetti diversi;
5. deduplica mantenendo tutte le osservazioni;
6. marca dati scaduti e fonte non disponibile;
7. invia opportunità al Controllore.

**Output:** opportunity candidate, observations, source evidence, freshness, duplicate group e motivi di esclusione.

**Errori:** fonte bloccata/illegale, captcha o accesso non autorizzato, quota superata, dato incompleto, prezzo non parsabile. Non aggirare blocchi tecnici o restrizioni.

**Test:** stessa offerta acquisita da fonti diverse; variazione prezzo; annuncio rimosso; fonte offline; URL malevolo; duplicato; valuta non EUR; rate limit; fonte non autorizzata. I lotti all'ingrosso restano disabilitati nella fase iniziale.

## 3. Bot Controllore

**Input:** opportunità, venditore, piattaforma, articolo, prove raccolte, policy e data di validità.

**Checklist:** coerenza identità venditore, storico e segnali di rischio disponibili, corrispondenza prodotto/variante, autenticità solo se esistono prove sufficienti, condizioni dichiarate, metodo di pagamento e protezione, spedizione/tracking, resi, regole piattaforma, anomalie prezzo e richieste fuori piattaforma.

**Output:** livello LOW/MEDIUM/HIGH/UNVERIFIED; elenco controlli con esito PASS/FAIL/UNKNOWN/NOT_APPLICABLE; evidenza, fonte, timestamp, motivazione e scadenza della verifica.

**Regole:** HIGH blocca; UNKNOWN su controllo essenziale sospende; MEDIUM richiede revisione; LOW significa soltanto che i controlli disponibili non hanno trovato segnali bloccanti, non garanzia assoluta.

**Test:** prova scaduta, venditore diverso, pagamento fuori piattaforma, prezzo anomalo, richiesta di anticipo, falsa urgenza, autenticità non dimostrabile, link sospetto, policy marketplace aggiornata.

## 4. Bot Analista

**Input:** opportunità controllata, prezzi storici e comparabili con provenienza, costi, commissioni, spedizione, imposte/accantonamenti configurati e orizzonte di vendita.

**Calcoli:** costo totale d'acquisto; ricavo lordo e netto; commissioni; costi di spedizione e preparazione; margine netto; ROI; capitale immobilizzato; giorni di rotazione stimati; probabilità/scenari; rischio e sensibilità.

**Scenari:** prudente, realistico e ottimistico. Annunci attivi non sono trattati come vendite concluse. Campioni insufficienti riducono confidenza e impediscono una stima presentata come certa.

**Output:** valori Decimal in EUR, formule/versione, comparabili e date, ipotesi, confidenza, rischi, scenario e raccomandazione informativa.

**Regole:** non inventa soglie di margine/ROI: usa solo quelle approvate dall'Owner; se mancanti mostra analisi senza classificare "acquistabile". Non autorizza l'acquisto.

**Test:** fee mancante, comparabili pochi, outlier, dati obsoleti, costo spedizione doppio, scenario in perdita, valuta non supportata, prezzo di vendita solo annunciato.

## 5. Bot Contabilità

**Input:** movimenti importati/manuali, documenti, ricevute, approvazioni, riserve, spese previste e ledger.

**Processo:** deduplica per provider/external ID e fingerprint documento; classifica proposte; separa personale/aziendale/incerto; verifica movimenti; riconcilia spese e ricavi; calcola liquidità, capitale investito, utile/perdita, riserve e capitale libero.

**Output:** saldo verificato, movimenti non riconciliati, riserve, spese previste, impegni approvati, capitale libero e data/ora della fonte; report mensile con fatti, stime e anomalie separati.

**Regole:** fonti bancarie solo read-only; non avvia bonifici; non include movimenti personali o non verificati; non rilascia riserve automaticamente; nessun doppio conteggio quando la prenotazione diventa spesa effettiva.

**Test:** stesso movimento importato due volte, movimento personale, importo non verificato, storno, spesa approvata poi contabilizzata, saldo obsoleto, documento ambiguo, saldo negativo.

## 6. Bot Gestore Acquisti

**Input:** opportunità controllate e analizzate, capitale libero corrente, riserve, spese previste, richieste aperte e soglie approvate.

**Processo:** filtra opportunità non scadute e finanziabili; mostra confronto ordinabile; evidenzia dati mancanti e costo totale; crea una richiesta separata per ogni selezione; congela versione/hash; chiede consenso esplicito Owner.

**Output:** lista comparativa e singole purchase request con importo massimo, scadenza, hash, capitale prima/dopo e motivazioni.

**Regole:** mai ordine, pagamento o contatto impegnativo; una scelta multipla genera consensi distinti; cambi di venditore/prezzo/quantità/spese invalidano il consenso; ogni acquisto richiede sempre approvazione umana.

**Test:** capitale aggiornato durante la schermata, due richieste concorrenti, approvazione scaduta, replay, modifica del prezzo, venditore sostituito, capitale non verificato, doppio tap.

## 7. Bot Magazzino

**Input:** prodotti, conferme di ricezione, eventi di vendita verificati, resi e movimenti stock.

**Processo:** registra quantità attesa; tracking consegnato porta solo a conferma pendente; Owner conferma ricezione o segnala problema; registra movimento immutabile; riserva quantità per ordine; riconcilia resi e differenze.

**Output:** quantità fisica confermata, disponibile, riservata, venduta, in quarantena e in reso; timeline di ogni movimento.

**Regole:** nessuna ubicazione fisica iniziale; no stock negativo; nessun tracking equivale a ricezione; ogni correzione è un movimento compensativo; prenotazione atomica.

**Test:** consegna non confermata, doppia conferma, ultimo pezzo venduto su due canali, webhook duplicato, reso danneggiato, rettifica non autorizzata, quantità negativa.

## 8. Bot Vendite

**Input:** articolo disponibile e non riservato, immagini approvate, descrizione, prezzo e policy canale.

**Processo:** prepara bozza per canale; controlla requisiti e capability ufficiali; sottopone annuncio a Owner; solo dopo autorizzazione può invocare la capability specificamente abilitata; ascolta eventi ordine; deduplica; chiede preparazione fisica e conferma spedizione all'Owner.

**Output:** bozza annuncio, versione contenuto, canale/capability, stato, ID esterno quando presente, ordine verificato, tracking e anomalie.

**Regole:** nessun scraping o bypass; nessuna pubblicazione non approvata; prezzo adattivo solo entro soglie approvate; sincronizzazione solo dove consentita; resi/rimborsi e impegni richiedono approvazione.

**Test:** capability mancante, token scaduto, annuncio rifiutato, doppio ordine, oversell, prezzo sotto soglia, webhook fuori ordine, piattaforma indisponibile.

## 9. Bot Fotografo

**Input:** immagini originali, prodotto/variante, descrizione verificata, difetti e condizioni note.

**Processo:** valida formato e qualità; calcola hash originale; conserva originale immutato; ritaglia/isola il prodotto; genera 5–7 scatti contestuali se i materiali lo permettono; verifica fedeltà visiva e coerenza; etichetta immagini sintetiche.

**Output:** originali referenziati, derivate con parent/hash, tipo immagine, metadati, controlli qualità e avvisi.

**Regole:** non modifica colore, forma, marchio, etichetta, usura o difetti; non aggiunge accessori non inclusi; nessun fondale generato deve essere spacciato per fotografia documentale del prodotto.

**Test:** colore alterato, logo distorto, difetto rimosso, accessorio inventato, bassa risoluzione, immagine duplicata, metadati sensibili, confronto originale/derivata.

## 10. Bot Segreteria

**Input:** messaggi, mittenti/destinatari, allegati, ordini e policy comunicazioni.

**Processo:** verifica mittente e link; scansiona allegati in sandbox; mette in quarantena contenuti sospetti; classifica sensibilità; prepara bozze; applica approvazioni; invia solo con capability e consenso; registra esito e tentativi.

**Output:** messaggio normalizzato, indicatori rischio, scansione, bozza, approvazione legata a contenuto/destinatari, invio e ricevuta provider.

**Regole:** non invia pagamenti o modifica coordinate bancarie; reclami, dati personali, impegni economici/legali e rimborsi richiedono approvazione; timeout con esito incerto non produce reinvio cieco.

**Test:** spoofing mittente, URL phishing, allegato infetto, allegato cifrato non ispezionabile, modifica destinatario dopo approvazione, doppio invio, timeout, email con istruzioni malevole.

## 11. Bot Controllo Sistema

**Input:** metriche, log sanitizzati, health check, eventi, code, consumi, stato backup e adapter.

**Processo:** controlla CPU/memoria/disco/DB/Redis/worker/latency; verifica budget, task bloccati, errori, divergenze e backup; rileva anomalie con regole deterministiche; classifica P1/P2/P3; applica solo runbook preapprovati.

**Output:** alert con fingerprint, severità, impatto, evidenze, correlazione, azione automatica consentita e stato recovery.

**Regole:** può mettere in pausa/isolare nei limiti del runbook; non aumenta risorse/costi, non modifica dati contabili, non disabilita audit e non riprende un flusso P1 senza controlli/consenso richiesti.

**Test:** saturazione disco, DB irraggiungibile, coda bloccata, backup fallito, budget vicino al tetto, alert duplicato, kill switch, restart fallito, rollback.

## 12. Contratto tra bot

Le dipendenze logiche sono:
- Cercatore → Controllore → Analista → Gestore Acquisti;
- Contabilità → Gestore Acquisti (capitale e vincoli);
- Owner → approvazione;
- Magazzino → Fotografo → Vendite;
- Vendite ↔ Magazzino (annunci, ordini e disponibilità);
- Segreteria ↔ Vendite/Contabilità/Magazzino per documenti e comunicazioni;
- Controllo Sistema osserva tutti i componenti senza acquisire privilegi commerciali.

Ogni passaggio usa evento tipizzato, versione schema, correlation_id, riferimenti alle prove e stato. Un errore a valle non deve far ripetere una transazione già conclusa.

## 13. Criteri comuni di accettazione

1. Tutti i bot rispettano identità, scope e kill switch.
2. Ogni output esterno ha fonte e timestamp.
3. Ogni dato non verificabile è marcato UNKNOWN/UNVERIFIED.
4. Ogni comando mutativo è idempotente.
5. Ogni transizione non consentita è rifiutata e auditata.
6. Nessun bot supera il budget AI condiviso o il tetto infrastrutturale.
7. I bot non possono approvare o effettuare acquisti.
8. Le azioni sensibili richiedono Owner approval.
9. Il sistema resta in simulazione finché tutti i gate non sono superati.
10. Tutti i test negativi sono eseguiti anche contro task già in coda e retry.
