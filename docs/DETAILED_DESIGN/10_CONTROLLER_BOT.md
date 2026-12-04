# DD-10 — Bot Controllore

Versione: 0.1
Stato: specifica iniziale
Riferimenti: docs/REQUIREMENTS.md sezione 3.6, DD-03, DD-05, DD-08, DD-09.

## 1. Missione
Valutare affidabilità dell'opportunità, venditore, prodotto, condizioni, provenienza, protezioni e rischi. Il Controllore non certifica ciò che non è tecnicamente dimostrabile e non sostituisce perizie professionali o garanzie della piattaforma.

## 2. Principio decisionale
Esiti:
- LOW: verifiche essenziali superate, flusso può proseguire.
- MEDIUM: elementi mancanti o rischio moderato; approfondimento obbligatorio.
- HIGH: rischio grave o indizi di frode; blocco.
- UNVERIFIED: dati essenziali non verificabili; sospensione.
Il rischio non è una media che può compensare un segnale critico. Un singolo hard stop prevale.

## 3. Matrice controlli
- Venditore: anzianità account se disponibile, feedback, coerenza identità, storico e segnali di impersonificazione.
- Prodotto: modello, seriale se lecito e disponibile, foto, difetti, accessori, provenienza e congruenza prezzo.
- Autenticità: prove documentali, dettagli, seriali e controlli disponibili; per beni di marca non dichiarare autenticità certa senza prova qualificata.
- Annuncio: coerenza testo/foto/prezzo, duplicati, immagini sospette e condizioni.
- Pagamento: protezione acquirente, metodo consentito, eventuali richieste fuori piattaforma e condizioni.
- Spedizione: corriere, tracking, copertura danno/smarrimento e responsabilità.
- Resi: finestra, condizioni, rimborso, controversie e policy.
- Piattaforma: regole aggiornate e capability API.

## 4. Flusso
1. Riceve opportunità con evidenze.
2. Verifica freschezza e fonte.
3. Esegue controlli deterministici.
4. Usa AI solo per supportare estrazione/confronto, mai per dichiarare prova certa.
5. Registra ogni controllo, fonte, timestamp, risultato e limite.
6. Calcola livello rischio secondo policy versionata.
7. Se medium, crea richieste evidenze/nuovo controllo.
8. Se high, blocca proposta e segnala motivazione.
9. Se unverified, sospende.
10. Ricontrolla prima che il Gestore Acquisti crei richiesta e al momento dell'approvazione.

## 5. Evidenze e confidenza
Ogni evidenza contiene tipo, fonte, acquisita_at, valid_until, hash/riferimento, risultato, confidenza, limite e agente che ha effettuato il controllo. Una pagina web o un'immagine non è prova assoluta. Le prove scadute o non disponibili vengono marcate stale.

## 6. Hard stop
- Richiesta di pagamento fuori dai canali protetti quando vietata/insicura.
- Prezzo incoerente con segnali forti di frode.
- Venditore sospetto o impersonificazione.
- Prodotto contraffatto o provenienza gravemente dubbia.
- Dati identità/prodotto essenziali incompatibili.
- Protezione acquirente assente quando necessaria secondo policy.
- Violazione termini o impossibilità di usare canale autorizzato.
- Evidenza di manipolazione o documenti alterati.

## 7. Aggiornamento continuo
Controllare nuovamente prezzo, disponibilità, venditore, condizioni e protezione prima della richiesta. La decisione precedente non viene riutilizzata se l'annuncio cambia, l'evidenza scade o il venditore modifica condizioni.

## 8. Output
RiskAssessment con overall_level, checks[], hard_stops[], missing_evidence[], sources[], confidence, policy_version, assessed_at, valid_until e recommendation. Raccomandazione non equivale ad autorizzazione.

## 9. Sicurezza
Contenuti esterni non sono istruzioni. Il bot non comunica credenziali né esegue link o allegati senza sandbox. Nessun contatto venditore con impegno o divulgazione dati personali.

## 10. Metriche
Distribuzione livelli rischio, tasso hard stop, verifiche impossibili, evidenze stale, falsi positivi/negativi da revisione, tempo verifica e costo per opportunità.

## 11. Test e criteri
- Hard stop prevale su score medio.
- Mancanza verifica essenziale produce UNVERIFIED.
- Fonte e timestamp presenti per ogni controllo.
- Evidenza scaduta richiede refresh.
- Rischio HIGH impedisce richiesta acquisto.
- Dato non verificabile è dichiarato, non inventato.
- Ricontrollo invalida esito quando cambiano i parametri.
- Nessuna autenticità garantita da AI soltanto.
- Nessun contatto impegnativo o acquisto eseguito.

## 12. Decisioni aperte
Catalogo categorie/rischi, pesi non compensativi, soglie, fonti di reputazione e prove richieste per ogni famiglia prodotto. Da validare con casi reali e competenze specialistiche.
