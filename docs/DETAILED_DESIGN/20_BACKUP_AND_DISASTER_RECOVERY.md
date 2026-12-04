# DD-20 — Backup, ripristino e disaster recovery

Versione: 0.1
Stato: specifica iniziale
Riferimenti: docs/REQUIREMENTS.md, docs/MASTER_DESIGN.md, DD-03, DD-17, DD-19.

## 1. Obiettivo
Proteggere dati e continuità operativa da guasti, errori, cancellazioni, compromissione e ransomware. Una copia è considerata affidabile solo dopo controlli di integrità e prove di ripristino.

## 2. Requisiti approvati
- Copie frequenti del database.
- Backup completo giornaliero.
- Seconda copia indipendente in UE; preferenza iniziale Scaleway, da verificare su costo e contratto.
- Cifratura in transito e a riposo.
- Verifica checksum/integrità.
- Restore test periodici in ambiente isolato.
- Retention iniziale backup tecnico: 90 giorni.
- Documenti amministrativi/fiscali conservati secondo obblighi applicabili.
- Accesso backup separato dai normali account applicativi.

## 3. Ambiti da proteggere
- PostgreSQL: dati, schema, ruoli e configurazioni non segrete.
- Object storage: originali, derivate, allegati, documenti e versioni.
- Configurazioni infrastrutturali e manifest.
- Audit e log secondo policy.
- Secret manager: backup/recovery sicuro dei metadati e chiavi secondo procedure separate; non copiare segreti in chiaro nel backup generale.
- Documentazione e runbook.

Redis è ricostruibile e non è fonte di verità; eventuali snapshot sono utili ma non sostituiscono DB/outbox.

## 4. Strategia database
- Backup frequenti e, se supportato, WAL/PITR.
- Backup completo giornaliero.
- Verifica automatica job, dimensione, checksum e catalogo.
- Test di restore su ambiente isolato.
- Conservare versione schema e coordinate temporali.
- Nessun restore sovrascrive produzione senza approvazione Owner e piano di riconciliazione.

RPO effettivo dipende da frequenza backup/PITR e deve essere misurato. Il valore massimo iniziale di 24 ore è soltanto limite di pianificazione se non esiste PITR; obiettivo inferiore da valutare su costo.

## 5. Object storage
Versioning ove disponibile, cifratura, retention, replica indipendente e checksum. Verificare che cancellazione account/oggetto non elimini entrambe le copie. Allegati in quarantena restano segregati.

## 6. Indipendenza e protezione
La seconda copia deve essere:
- account/progetto separato;
- credenziali separate;
- accesso limitato;
- cifrata con chiavi separate;
- protetta da cancellazione accidentale/ransomware;
- collocata in UE;
- verificabile senza dipendere dal provider primario.

## 7. Chiavi
Cifratura con gestione chiavi separata dal backup. Documentare recovery key, custodia, rotazione e accesso emergenza. La perdita delle chiavi rende inutilizzabile il backup; il test include il recupero chiavi.

## 8. Restore procedure
1. Dichiarare incidente e congelare scritture.
2. Identificare punto ripristino e ambito.
3. Verificare checksum e provenienza backup.
4. Recuperare chiavi tramite procedura autorizzata.
5. Ripristinare in ambiente isolato.
6. Verificare schema, conteggi, vincoli e integrità audit.
7. Eseguire test applicativi e riconciliazione.
8. Ottenere approvazione Owner per restore produzione.
9. Ripristinare e monitorare.
10. Documentare scostamenti e dati persi.

## 9. RPO/RTO
Valori iniziali proposti da validare:
- RPO massimo di pianificazione 24 ore con backup giornaliero; target inferiore se PITR sostenibile.
- RTO obiettivo 4 ore per servizio essenziale.
Non sono garanzie finché misurati in esercitazioni e compatibili con budget/architettura.

## 10. Test
- Backup giornaliero eseguito e verificato.
- Copia indipendente raggiungibile con credenziali separate.
- Checksum corrispondente.
- Restore DB da backup completo.
- PITR a timestamp se abilitato.
- Restore oggetti e relazioni metadati.
- Recovery chiavi testato.
- RPO/RTO misurati.
- Restore non altera produzione durante il test.
- Report test archiviato e alert su fallimento.

## 11. Metriche e alert
Last successful backup, backup age, duration, bytes, checksum, replica lag, retention compliance, restore success, RPO observed, RTO observed, storage cost e key recovery status.

## 12. Decisioni aperte
Provider primario e secondario, frequenza esatta, PITR, cifratura/chiavi, immutabilità, costo storage/egress, calendario restore drill e RPO/RTO definitivi.
