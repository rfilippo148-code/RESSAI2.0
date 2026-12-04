# DD-35 — Specifica contabile, capitale libero e budget tecnici

Versione: 0.1  
Stato: specifica funzionale/tecnica; formule da validare con consulente contabile  
Riferimenti: DD-06, DD-07, DD-08, DD-25, DD-26, DD-28.

## 1. Separazione dei tre patrimoni logici

RESSAI deve mostrare e trattare tre aggregati distinti:
1. **Capitale commerciale:** capitale iniziale approvato di 500 EUR e successivi flussi aziendali verificati.
2. **Budget AI:** tetto di 30 EUR per mese, condiviso dai dieci bot.
3. **Budget infrastruttura:** tetto di 20 EUR per mese, distinto dal budget AI.

I due budget tecnici non sono liquidità commerciale e non sono automaticamente finanziati dal capitale commerciale. Un aumento di uno dei tetti richiede consenso esplicito, costo e motivazione prima della modifica. Un bot non può modificare questi valori.

## 2. Ledger commerciale

Ogni movimento è un evento finanziario immutabile con:
- identificativo interno;
- fonte e identificativo esterno;
- tipo (income/expense/adjustment/reversal);
- importo positivo Decimal e valuta;
- data operazione e data acquisizione;
- stato verifica;
- classificazione business/personal/unknown;
- documento/evidenza;
- allocazioni a prodotto/ordine/categoria;
- attore, audit e correlation ID.

Un movimento personale o non verificato non entra nel capitale libero. Un movimento dubbio rimane escluso fino a verifica. La correzione avviene con storno e nuova registrazione, non editando il valore storico.

## 3. Calcolo del capitale

Definizioni:
- liquidità iniziale approvata;
- entrate aziendali verificate;
- uscite aziendali verificate;
- riserve attive;
- spese previste ancora non contabilizzate;
- impegni d'acquisto approvati ma non ancora contabilizzati.

Formula:

`Liquidità verificata = capitale iniziale + entrate verificate - uscite verificate`

`Capitale libero = liquidità verificata - riserve attive - spese previste non contabilizzate - acquisti approvati non riconciliati`

Il capitale libero può essere negativo; in tal caso nessun nuovo acquisto è finanziabile. Il sistema non tronca il saldo a zero nel calcolo interno; la UI può evidenziare "0 EUR utilizzabili" mantenendo il valore negativo nel dettaglio.

### 3.1 Regola anti doppio conteggio

Quando una spesa prevista viene pagata/registrata:
- la spesa prevista viene marcata contabilizzata o chiusa;
- la riserva corrispondente viene consumata/rilasciata;
- il movimento effettivo viene registrato;
- l'aggiornamento avviene in transazione coerente.

Quando un acquisto approvato viene riconciliato:
- la riserva acquisto non deve rimanere tra gli impegni;
- il costo effettivo viene registrato;
- differenza tra importo autorizzato ed effettivo è evidenziata;
- eventuale eccedenza richiede nuova approvazione se supera il massimo autorizzato.

## 4. Riserva per acquisto

Stati:
- active: capitale sottratto dal libero;
- consumed: spesa riconciliata e movimento effettivo registrato;
- released: nessun impegno esterno pendente e riserva liberata;
- disputed: esito incerto, capitale ancora indisponibile.

La riserva nasce nella stessa transazione dell'approvazione. Non esiste un intervallo nel quale una richiesta è approvata ma il capitale non è impegnato. Una richiesta scaduta/rifiutata non crea riserva. La revoca è consentita soltanto prima di qualsiasi effetto esterno e con audit.

## 5. Acquisti concorrenti

Tutte le operazioni che cambiano capitale libero (approvazione, riserva, rilascio, movimento, spesa prevista, riserva fiscale) usano la stessa strategia di lock/serializzazione.

Scenario di test:
- capitale libero 100 EUR;
- due richieste concorrenti da 70 EUR;
- una sola approvazione può riuscire;
- l'altra deve ricevere capitale insufficiente;
- nessuna combinazione di retry o doppio click può creare due riserve.

Il lock deve essere coerente per tutte le route mutative, non soltanto per approve.

## 6. Budget AI mensile

Il budget AI è condiviso dai dieci bot:
- limite iniziale: 30 EUR per periodo mensile;
- prenotazione prima della chiamata, stimata sul costo massimo;
- costo effettivo riconciliato al termine;
- eventuale differenza liberata;
- timeout con costo incerto mantiene la prenotazione fino a riconciliazione;
- se la chiamata non parte, prenotazione rilasciata con prova;
- superamento non autorizzato bloccato.

La selezione modello considera task, capacità, qualità minima, regione, disponibilità e costo stimato. Modello economico non idoneo non deve essere selezionato solo per prezzo. Fallback è consentito soltanto se policy e budget lo permettono.

### 6.1 Esaurimento budget

Quando il residuo non copre il costo massimo:
1. evitare attività non essenziali;
2. ridurre frequenza o batch;
3. riutilizzare cache/dati freschi dove lecito;
4. selezionare profilo meno costoso se idoneo;
5. sospendere task non critici;
6. mostrare costo e motivazione di eventuale aumento;
7. attendere approvazione Owner.

Non trasferire fondi dal capitale commerciale.

## 7. Budget infrastruttura

Il tetto iniziale è 20 EUR/mese, separato dall'AI. La misurazione deve usare:
- fatture o API billing del provider;
- consumo storage/egress;
- risorse compute e database;
- backup e logging;
- costi una tantum separati dai ricorrenti.

Il costo stimato non è il costo effettivo. Il sistema deve indicare data dell'ultima sincronizzazione e fonte. Se il provider non espone billing API, importare documento/fattura e marcare il dato fino a verifica.

Nessun autoscaling può aumentare la spesa oltre tetto. Prima ottimizzare, ridurre attività non essenziali e poi proporre un upgrade; non applicarlo automaticamente.

## 8. Report

Dashboard giornaliera:
- capitale verificato;
- riserve e spese previste;
- capitale libero;
- richieste pending/approved;
- budget AI limite/speso/prenotato/residuo;
- budget infrastruttura limite/speso/stimato/residuo;
- costi incerti e dati stale.

Report mensile:
- saldo iniziale/finale;
- entrate e uscite verificate;
- utile/perdita gestionale;
- capitale investito e stock;
- riserve;
- costi AI e infrastruttura;
- scostamento budget;
- movimenti non riconciliati;
- stime separate dai dati certi.

## 9. Regole contabili e fiscali

Le formule qui sono di controllo gestionale, non sostituiscono contabilità fiscale ufficiale. IVA, imposte, deducibilità, documenti obbligatori, regime applicabile e retention devono essere validati con professionista competente prima dell'uso reale. Non inventare aliquote o accantonamenti: valori non configurati sono indicati come non determinati.

## 10. Criteri di accettazione

1. Movimenti personali/non verificati esclusi dal capitale libero.
2. Duplicato provider/external ID non modifica il saldo.
3. Storno conserva il movimento originario.
4. Spesa prevista contabilizzata non viene sottratta due volte.
5. Acquisto approvato riservato una sola volta.
6. Esito incerto mantiene capitale riservato.
7. Due acquisti concorrenti non superano il capitale.
8. Budget AI 30 EUR condiviso tra tutti i bot.
9. Budget infrastruttura 20 EUR indipendente.
10. Nessun budget viene aumentato da bot, worker o autoscaling.
11. Nessun trasferimento automatico dal capitale commerciale.
12. Ogni dato finanziario espone fonte, verifica e timestamp.
