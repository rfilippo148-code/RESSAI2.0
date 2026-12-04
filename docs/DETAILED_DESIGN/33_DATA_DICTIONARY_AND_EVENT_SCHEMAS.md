# DD-33 — Dizionario dati e formati canonici di eventi

Versione: 0.1  
Stato: proposta di contratto; da implementare e versionare  
Riferimenti: DD-03, DD-04, DD-26, DD-28.

## 1. Obiettivo

Stabilire formati comuni per gli scambi tra moduli e bot. Gli esempi sono contratti logici, non dichiarano endpoint o tabelle già implementati. Prima di introdurli, confrontare con gli schemi Pydantic/SQLAlchemy esistenti e versionare le modifiche.

## 2. Regole di serializzazione

- JSON UTF-8.
- UUID in stringa canonica.
- Timestamp ISO 8601 UTC con suffisso Z.
- Importi come stringhe decimali, ad esempio `"12.50"`.
- Valute ISO 4217 esplicite; in questa fase operativa EUR soltanto.
- Nessun float per denaro.
- Campi sconosciuti rifiutati per comandi mutativi.
- Campi opzionali espliciti come null; non confondere zero, null e dato assente.
- URL memorizzato come dato non attendibile, validato prima dell'uso.
- Identificativi esterni sempre qualificati da provider/account/ambiente.

## 3. Event envelope

Ogni evento interno usa il seguente formato logico:

```json
{
  "event_id": "uuid",
  "event_type": "opportunity.updated",
  "schema_version": 1,
  "occurred_at": "2026-12-04T12:00:00Z",
  "producer": "CERCATORE",
  "correlation_id": "uuid",
  "causation_id": null,
  "aggregate": {
    "type": "opportunity",
    "id": "uuid",
    "version": 4
  },
  "idempotency_key": "opaque-key",
  "data": {},
  "trace": {
    "task_id": "uuid",
    "policy_version": "1"
  }
}
```

Regole:
- event_id è univoco e immutabile.
- schema_version cambia quando la struttura non è retrocompatibile.
- aggregate.version cresce in modo monotono per l'aggregato.
- causation_id collega l'evento che ha provocato quello corrente.
- data contiene solo campi necessari, non segreti.
- eventi sensibili non contengono token, password o dati bancari completi.

## 4. Comando mutativo

```json
{
  "command_id": "uuid",
  "command_type": "purchase_request.create",
  "schema_version": 1,
  "requested_at": "2026-12-04T12:00:00Z",
  "actor": {
    "type": "owner",
    "id": "uuid"
  },
  "correlation_id": "uuid",
  "idempotency_key": "opaque-key",
  "expected_version": null,
  "payload": {}
}
```

Il server determina actor e permessi dalla sessione autenticata; non si fida del campo actor inviato dal client. Il campo è qui solo descrittivo del contratto interno.

## 5. Riferimento monetario

```json
{
  "amount": "125.50",
  "currency": "EUR",
  "amount_type": "maximum_total_cost",
  "observed_at": "2026-12-04T12:00:00Z",
  "source": "verified_offer"
}
```

Non sommare valute diverse senza un servizio FX approvato, timestamp del tasso, provider e policy di arrotondamento. Fino a quel momento le richieste di acquisto non-EUR sono bloccate.

## 6. Evidenza

```json
{
  "evidence_id": "uuid",
  "subject_type": "seller",
  "subject_id": "uuid",
  "evidence_type": "platform_profile",
  "source": {
    "provider": "marketplace",
    "external_id": "opaque-id",
    "url": "https://example.invalid/item",
    "captured_at": "2026-12-04T12:00:00Z"
  },
  "result": "unknown",
  "confidence": "low",
  "valid_until": null,
  "content_hash": "sha256:...",
  "limitations": ["source does not expose identity verification"]
}
```

Le prove non vengono sovrascritte; una nuova osservazione crea nuova evidenza e può invalidare la precedente.

## 7. Opportunità e valutazione

L'opportunità canonica mantiene separati:
- prodotto normalizzato;
- singole osservazioni di fonte;
- identità venditore;
- prove e controlli;
- analisi e scenari;
- stato workflow.

Non inserire il prezzo di una fonte come attributo immutabile del prodotto: il prezzo appartiene all'osservazione.

## 8. Approvazione

L'oggetto approvabile contiene almeno:
- request_id e version;
- seller/source;
- product/variant/condition;
- quantity;
- item price, shipping, fees, total maximum;
- currency;
- evidence references e timestamp;
- controller assessment e analyst result con versioni;
- capital snapshot e timestamp;
- expires_at;
- canonical_parameter_hash.

L'endpoint riceve soltanto request_id, expected_version, hash mostrato e conferma esplicita; il server ricalcola e confronta tutti i dati. Non accettare dal client importi o identità approvatore come autorità.

## 9. Stati di errore standard

| Codice | Significato | Retry |
|---|---|---|
| VALIDATION_ERROR | Schema o valore non valido | No finché input non cambia |
| UNAUTHENTICATED | Sessione non valida | Dopo login |
| FORBIDDEN | Permesso assente | No |
| POLICY_DENIED | Regola di dominio non soddisfatta | No |
| STALE_VERSION | Versione superata | Ricaricare e rivalutare |
| EXPIRED | Dato o richiesta scaduti | Refresh e nuova richiesta |
| IDEMPOTENCY_CONFLICT | Stessa chiave, payload diverso | No; indagine |
| BUDGET_EXCEEDED | Budget tecnico raggiunto | Dopo periodo o consenso a nuova policy |
| CAPITAL_INSUFFICIENT | Capitale libero insufficiente | Dopo nuova situazione contabile |
| DEPENDENCY_UNAVAILABLE | Dipendenza indisponibile | Solo retry idempotente |
| OUTCOME_UNCERTAIN | Esito esterno non verificato | Riconciliare, non ripetere |
| KILL_SWITCH_ACTIVE | Sistema/bot in pausa | Solo dopo sblocco autorizzato |

## 10. Versionamento

- API e schema eventi versionati separatamente.
- Consumer supportano la versione corrente e quella precedente durante rollout quando necessario.
- Campi aggiunti opzionali possono essere retrocompatibili; rimozioni/ridenominazioni richiedono nuova versione.
- Ogni evento archiviato conserva la versione dello schema.
- Migrazioni dati e aggiornamenti consumer sono coordinati.
- Nessun deploy consumer prima che i produttori abbiano compatibilità testata.

## 11. Test di contratto

- serializzazione Decimal senza perdita precisione;
- timestamp UTC e gestione timezone;
- rifiuto campi extra nei comandi;
- compatibilità schema versione precedente;
- eventi duplicati/out-of-order;
- stessa idempotency key con payload diverso;
- campi sensibili assenti;
- URL malevolo trattato come dato non attendibile;
- valuta non supportata rifiutata;
- hash parametri approvazione stabile e canonico.
