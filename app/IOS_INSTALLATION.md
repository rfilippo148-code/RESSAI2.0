# RESSAI — percorso di compilazione e installazione iOS

## Stato attuale

- Il progetto Flutter è compilabile su runner macOS tramite GitHub Actions.
- La pipeline iOS standard genera una build Release non firmata (Runner.app).
- La build non firmata è un artefatto tecnico: **non può essere installata direttamente su iPhone**.
- La pipeline privata Ad Hoc è predisposta, ma richiede certificato Apple Distribution, provisioning profile Ad Hoc e identificativi Apple validi.
- Non sono stati configurati certificati, profili, account Apple, credenziali o servizi a pagamento.

## Vincolo del dispositivo disponibile

Con il solo iPhone non è possibile eseguire Xcode o firmare localmente l'app. Il runner macOS di GitHub Actions può compilare il progetto nel cloud, ma la firma deve comunque usare materiali Apple validi.

Non esiste un passaggio sicuro che trasformi una build iOS non firmata in un'app installabile senza firma e provisioning validi.

## Percorso privato previsto

1. Definire il Bundle Identifier definitivo di RESSAI.
2. Disporre di un'iscrizione attiva all'Apple Developer Program.
3. Registrare l'UDID dell'iPhone nell'account Apple Developer.
4. Creare un certificato Apple Distribution e un provisioning profile Ad Hoc che includa l'iPhone.
5. Conservare i materiali di firma esclusivamente nei GitHub Actions Secrets, mai nel repository o in chat.
6. Avviare il workflow iOS Private Ad Hoc Build.
7. Scaricare la IPA firmata e installarla sul dispositivo registrato.
8. Verificare avvio, login, connessione API e WebSocket, gestione sessione e notifiche.

## Regole di sicurezza

- Nessun certificato, chiave privata, password, provisioning profile o UDID deve essere inviato in chat.
- Nessun ordine, pagamento o effetto commerciale reale viene abilitato dalla sola installazione.
- La modalità operativa reale di RESSAI resta subordinata alle verifiche di sicurezza, alla simulazione prevista e all'approvazione esplicita dell'utente.
- Non acquistare abbonamenti o servizi e non aumentare i budget senza autorizzazione esplicita.

## Criterio di completamento

La fase di installazione è completata solo dopo aver verificato una IPA firmata, installata e avviata sull'iPhone reale. Una build non firmata o il solo esito positivo della compilazione non soddisfano questo criterio.
