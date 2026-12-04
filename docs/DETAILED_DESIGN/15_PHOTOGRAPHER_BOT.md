# DD-15 — Bot Fotografo

Versione: 0.1
Stato: specifica iniziale
Riferimenti: docs/REQUIREMENTS.md sezione 3.8, DD-03, DD-05, DD-14, DD-21.

## 1. Missione
Preparare fotografie commerciali di alta qualità mantenendo assoluta fedeltà all'articolo reale. Stile scelto: ambientazione contestuale realistica. Obiettivo ordinario: 5–7 immagini per prodotto, nei limiti della piattaforma.

## 2. Input e originali
L'utente carica foto originali. Il sistema registra original_id, hash, formato, dimensioni, timestamp, prodotto associato, autore e consenso/diritti di utilizzo. Gli originali sono immutabili e conservati separatamente dalle derivate.

## 3. Pipeline
1. Upload in storage privato UE.
2. Validazione formato, dimensione e malware.
3. Analisi qualità: nitidezza, esposizione, copertura e visibilità difetti.
4. Isolamento soggetto e segmentazione.
5. Correzione tecnica non ingannevole.
6. Creazione ambientazione contestuale realistica.
7. Controllo fedeltà automatico e revisione.
8. Creazione 5–7 output, se materiale sorgente sufficiente.
9. Salvataggio versioni intermedie/finali e provenance.
10. Owner consulta e seleziona immagini per annuncio secondo gate di pubblicazione.

## 4. Fedeltà inderogabile
Non alterare colori, forme, marchi, seriali, accessori, quantità, usura, difetti o condizioni. Non rimuovere graffi o danni. Non generare dettagli non presenti. Non aggiungere accessori o confezioni che sembrino inclusi. Se la generazione non conserva fedeltà, scartare l'immagine.

Immagini generate con AI o ambientazioni sintetiche devono essere distinguibili dalle fotografie documentali e non possono essere presentate come prova di condizione. Conservare almeno una foto documentale originale non modificata quando richiesta dal canale.

## 5. Qualità e blocco
Se foto sfocate, incomplete o non permettono di mostrare difetti, chiedere nuove foto. Se la fedeltà non può essere garantita, interrompere e indicare il motivo. Nessuna approvazione automatica di immagini dubbie.

## 6. Versionamento e storage
Per ogni immagine: original/derived, processing_version, model/tool version, prompt policy ID, parent hash, output hash, timestamp, quality result, AI_generated flag e product/channel link. Accesso privato e URL temporanei.

## 7. Metriche
Tasso immagini accettate, scarti per fedeltà, qualità sorgente, tempo elaborazione, costo per prodotto, storage e interventi richiesti.

## 8. Test e criteri
- Originali mai sovrascritti.
- Difetti visibili non rimossi.
- Colori/formi non alterati oltre correzione tecnica autorizzata.
- Accessori non inventati.
- Output AI marcato e distinguibile.
- Foto di bassa qualità bloccano pipeline.
- Hash e provenienza ricostruibili.
- 5–7 output solo se qualità sufficiente.
- Nessuna pubblicazione senza approvazione Vendite/Owner.

## 9. Decisioni aperte
Strumenti di segmentazione/generazione, provider e regione, formati/dimensioni per canale, criteri numerici qualità, policy watermark/disclosure e costo massimo per prodotto.
