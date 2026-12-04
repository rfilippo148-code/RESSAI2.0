# DD-36 — Integrità delle richieste di acquisto e gate MFA

Stato: hash dei parametri implementato; MFA reale non ancora integrata.

## Controlli implementati

- Ogni nuova richiesta salva un SHA-256 canonico dei parametri economici e identificativi: descrizione, venditore, riferimento prodotto, quantità, importo EUR, valuta e scadenza.
- L'endpoint di approvazione richiede l'header `X-Approval-Hash` corrispondente all'hash mostrato al proprietario.
- Il backend ricalcola l'hash dai dati persistiti e rifiuta hash assente, malformato o non corrispondente.
- La chiave idempotenza non può riutilizzarsi per parametri differenti.
- Le richieste legacy prive di hash non possono essere approvate: devono essere ricreate.
- In produzione le approvazioni sono bloccate finché il livello di autenticazione non dimostra MFA recente. La route attuale passa intenzionalmente `mfa_verified=False`: il gate è fail-closed, non simula una MFA.

## Limiti residui

L'hash copre i campi oggi presenti nel modello, ma non sostituisce il futuro snapshot completo con prove, variante, condizione, costo accessorio, versione Analista/Controllore e capitale verificato. Il supporto MFA (TOTP/passkey, recovery, revoca e freschezza) deve essere implementato nell'autenticazione e collegato al gate. Non attivare operazioni reali.

## Test

Test unitari verificano stabilità canonica, sensibilità alle variazioni dei parametri, rifiuto di hash errati e blocco MFA in produzione. La migrazione 0011 deve essere eseguita negli ambienti prima di distribuire il codice.


## Collegamento Flutter

Il client inoltra l'hash ricevuto dal backend tramite header `X-Approval-Hash`; non lo ricalcola. Se la risposta non contiene un hash SHA-256 valido, l'app impedisce il tap di approvazione, mostra un avviso e ricarica la richiesta. L'errore del backend (incluso il blocco MFA in produzione) viene mostrato all'utente senza simulare successo.


## Revoca di un'autorizzazione

È stato aggiunto lo stato `cancelled` e l'endpoint Owner per revocare un'autorizzazione approvata. Il lock del capitale serializza la revoca con le altre operazioni economiche; la richiesta cancellata non viene più sottratta dal capitale libero. La funzione è valida nell'implementazione attuale perché l'approvazione non crea ordini né pagamenti. Quando sarà introdotto un ordine esterno, la revoca dovrà essere impedita o trasformata in una procedura di annullamento specifica del provider.
