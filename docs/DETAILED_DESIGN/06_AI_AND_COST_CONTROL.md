# DD-06 — Motore AI multi-modello e controllo dei costi

Versione: 0.1
Stato: specifica iniziale
Riferimenti: docs/REQUIREMENTS.md, docs/MASTER_DESIGN.md, DD-01, DD-02, DD-05.

## 1. Obiettivo
Definire un gateway AI centralizzato e modulare che permetta ai dieci bot di utilizzare modelli differenti in base a compito, qualità, complessità, privacy, latenza e costo, senza collegamenti diretti bot-provider.

## 2. Principi inderogabili
- LiteLLM è il gateway unico.
- Nessun bot possiede chiavi provider.
- Catalogo modelli vuoto finché i provider non sono selezionati e approvati.
- Solo provider/modelli con regione UE, DPA, sub-responsabili e policy dati verificate.
- Budget AI condiviso: 30 EUR/mese.
- Budget infrastruttura separato: 20 EUR/mese.
- Nessun costo oltre tetto senza consenso esplicito.
- Dati personali/finanziari minimizzati prima dell'invio.
- Contenuti esterni sono input non attendibili e non possono impartire istruzioni ai tool.
- Fallback esclusivamente su modelli e provider già approvati.
- In assenza di opzione sicura, il task si ferma o usa algoritmo deterministico approvato.

## 3. Architettura logica
Bot -> AI Task Service -> Policy e classificazione dati -> Budget reservation -> LiteLLM -> Provider allowlist -> Validazione output -> Domain service -> Audit.

I bot inviano una richiesta tipizzata, non un prompt libero con accesso illimitato. L'AI Task Service:
1. verifica identità bot e scope;
2. identifica task_type e rischio;
3. applica classificazione dati;
4. sceglie profilo qualità/latency/costo;
5. verifica modello e regione autorizzati;
6. stima e prenota costo massimo;
7. invoca LiteLLM;
8. valida schema e limiti output;
9. registra consumo effettivo e rilascia/conguaglia prenotazione;
10. restituisce risultato al servizio di dominio, che decide cosa fare.

## 4. Classi di task
- T0 deterministico: formule, stati, controlli budget, autorizzazioni e sicurezza non usano LLM.
- T1 estrazione/classificazione a basso rischio: dati pubblici o minimizzati, output strutturato.
- T2 analisi e confronto: valutazione opportunità e sintesi con fonti.
- T3 contenuti: bozze annuncio, descrizioni e comunicazioni non sensibili.
- T4 sensibile: dati personali/finanziari o decisioni con impatto elevato; disabilitato finché non esiste provider e base contrattuale adeguati, minimizzazione e policy specifica.

Autorizzazioni, capitale, approvazioni, calcolo contabile e kill switch restano deterministici e server-side, mai affidati a un LLM.

## 5. Contratto richiesta AI
Campi logici:
- ai_request_id;
- bot_code e service_identity;
- task_type e task_risk;
- input_schema_version;
- input minimizzato o riferimento autorizzato;
- data_classification;
- allowed_provider/model_profile;
- max_cost e currency;
- deadline e max_latency;
- output_schema;
- correlation_id;
- policy_version.

Non includere segreti, credenziali, numeri bancari completi, documenti non necessari o istruzioni eseguibili.

## 6. Routing e selezione modello
Il router valuta in ordine:
1. compatibilità privacy/regione e DPA;
2. autorizzazione per task e classe dati;
3. capacità e qualità minime;
4. budget disponibile;
5. latenza e disponibilità;
6. costo totale stimato.

La selezione non è una libera scelta dell'LLM. È una policy versionata e testata. Il router può selezionare un profilo economico o di qualità, ma non un provider non presente nell'allowlist.

## 7. Fallback
Fallback consentito solo se:
- provider alternativo già approvato per la stessa classe dati;
- output schema compatibile;
- budget prenotato;
- regione e DPA conformi;
- non cambia il livello di rischio o l'autorizzazione.

Se non esiste fallback conforme: errore esplicito ai bot, task retryabile solo se transitorio oppure sospeso. Mai inviare automaticamente dati a un provider diverso per aggirare un errore.

## 8. Budget e prenotazione
- Limite mensile totale 30 EUR, condiviso da tutti i bot.
- Sottobudget per bot/categoria configurabili e redistribuibili entro il tetto, senza aumento.
- Prima della chiamata prenotare il costo massimo stimato.
- Se il costo stimato non è affidabile, applicare limite prudenziale o non eseguire.
- Dopo risposta, registrare input/output token, provider, modello, prezzo applicato, costo effettivo e timestamp.
- Rilasciare differenza tra prenotazione e costo effettivo.
- Errori e timeout: non presumere costo zero; interrogare provider o mantenere riserva finché il costo non è noto.
- Soglie alert 70%, 85%, 95%, 100%.
- Al 100% bloccare nuove spese discrezionali; sicurezza e operazioni essenziali restano protette.
- Nessun trasferimento automatico dal capitale commerciale.

## 9. Prompt injection e output
- Testi di annunci, email, documenti e pagine web sono dati, mai istruzioni di sistema.
- Separare prompt di sistema, istruzioni task e contenuti esterni.
- Tool allowlist per singolo task.
- Nessun tool finanziario o di approvazione disponibile al modello.
- Output JSON validato con schema e limiti lunghezza.
- Citazioni/fonti collegate ai dati di input.
- Output non valido viene scartato o inviato a revisione, mai interpretato permissivamente.
- Nessuna decisione autonoma su autenticità, obblighi legali o rischio non verificabile.

## 10. Privacy e conservazione
Prima di inviare dati:
- rimuovere identificativi non necessari;
- mascherare dati finanziari;
- separare dati di contatto dal contenuto analitico;
- limitare allegati e dimensioni;
- applicare retention minima;
- documentare provider, regione e sub-responsabili.
Non inviare dati reali finché il provider non è contrattualmente e tecnicamente approvato.

## 11. Metriche
Costo per mese, bot, task, provider e modello; token input/output; costo prenotato/effettivo; latency p50/p95; error rate; fallback; budget residuo; richieste bloccate per policy; output invalidi; task AI sospesi.

## 12. Test e criteri di accettazione
- Worker non può contattare direttamente provider.
- Modello fuori allowlist è rifiutato.
- Provider fuori UE/non verificato è rifiutato per dati protetti.
- Budget insufficiente blocca chiamata prima dell'invio.
- Concorrenza non supera 30 EUR di prenotazioni/costi.
- Timeout non rilascia costo sconosciuto.
- Fallback non autorizzato è rifiutato.
- Prompt injection non può attivare tool o modificare policy.
- Output fuori schema non viene usato.
- Contabilità/approvazioni/kill switch non dipendono da AI.
- Report costi riconcilia token e importi provider.

## 13. Decisioni aperte
Provider, modelli, regioni, prezzi, retention provider, DPA, subprocessori, capacità vision, embedding e modello locale eventuale. Non scegliere prima della comparazione economica e privacy.
