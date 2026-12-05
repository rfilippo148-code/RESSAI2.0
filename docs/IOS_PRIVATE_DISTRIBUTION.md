# RESSAI — distribuzione iOS privata

## Obiettivo

Preparare un pacchetto iOS installabile esclusivamente sui dispositivi registrati, senza pubblicare RESSAI sull'App Store. Il flusso scelto è **Ad Hoc distribution**.

La build non firmata è già verificata. Il workflow .github/workflows/ios-private-adhoc.yml prepara una IPA firmata solo quando vengono configurati i segreti Apple richiesti.

## Prerequisiti Apple

- Iscrizione attiva all'Apple Developer Program (necessaria per Ad Hoc).
- Certificato **Apple Distribution** esportato in un file PKCS#12 (.p12) con password.
- Dispositivo iPhone registrato nell'account Apple Developer tramite il suo UDID.
- Provisioning Profile di tipo **Ad Hoc** che includa l'App ID e l'UDID dell'iPhone.
- Team ID Apple Developer.
- Bundle Identifier univoco e definitivo per RESSAI.

Non inviare certificati, password, chiavi private, provisioning profile o UDID in chat. I file e i valori sensibili vanno inseriti esclusivamente nei GitHub Actions Secrets.

## GitHub Actions Secrets richiesti

| Secret | Contenuto |
|---|---|
| IOS_CERTIFICATE_BASE64 | Certificato .p12 codificato Base64 |
| IOS_CERTIFICATE_PASSWORD | Password del file .p12 |
| IOS_PROVISIONING_PROFILE_BASE64 | Provisioning Profile Ad Hoc codificato Base64 |
| IOS_TEAM_ID | Team ID di 10 caratteri |
| IOS_BUNDLE_ID | Bundle Identifier, formato reverse-DNS |

Il workflow decodifica i materiali sul runner macOS, verifica che Team ID e Bundle Identifier coincidano con il profilo, importa il certificato in un portachiavi temporaneo, compila e firma l'archivio, esporta una IPA Ad Hoc e carica l'artefatto per 7 giorni. Il portachiavi temporaneo e i file locali di firma vengono rimossi al termine.

## Avvio

Dopo aver configurato tutti i cinque GitHub Actions Secrets:

1. Aprire il repository GitHub e la scheda **Actions**.
2. Selezionare **iOS Private Ad Hoc Build**.
3. Premere **Run workflow** sul branch main.
4. Attendere il completamento e scaricare l'artefatto ressai-ios-private-adhoc.

## Limiti e sicurezza

- La distribuzione Ad Hoc non pubblica l'app sull'App Store, ma consente l'installazione solo sui dispositivi inclusi nel profilo.
- La registrazione dei dispositivi e il provisioning dipendono da Apple.
- I profili Ad Hoc hanno una scadenza e devono essere rinnovati.
- La pipeline non crea né acquista certificati, non registra dispositivi e non modifica impostazioni Apple.
- Nessuna credenziale deve essere salvata nel repository o nei file Flutter.
- La pipeline non abilita ordini, pagamenti o integrazioni operative di RESSAI.
- Il Bundle Identifier deve essere deciso prima di creare l'App ID e il provisioning profile; non viene inventato automaticamente.

## Caso: si dispone soltanto di un iPhone

Con il solo iPhone non è possibile eseguire Xcode, creare localmente una firma iOS di sviluppo o installare direttamente una build non firmata. GitHub Actions può compilare l'app su un runner macOS, ma una build non firmata non è installabile su un iPhone.

Le strade realistiche sono:

- **Senza abbonamento Apple:** si può continuare a sviluppare e verificare il codice e generare build non firmate nel cloud. Per la firma gratuita di sviluppo e l'installazione diretta tramite Xcode serve comunque l'accesso a un Mac con Xcode; la firma gratuita ha inoltre limiti e scadenza breve.
- **Distribuzione privata senza Mac personale:** Apple Developer Program a pagamento, certificato e profilo Ad Hoc, più la pipeline cloud già predisposta. L'abbonamento non viene attivato né acquistato automaticamente.

Quindi, finché non sarà disponibile una delle condizioni necessarie alla firma, RESSAI può essere sviluppato e testato nelle pipeline, ma non può essere installato come app nativa sul solo iPhone. Non chiedere all'utente di inviare certificati, password o chiavi private in chat.

## Stato

- [x] Build iOS Release non firmata.
- [x] Pipeline di firma privata Ad Hoc predisposta nel repository.
- [ ] Apple Developer Program e certificato disponibili.
- [ ] Bundle Identifier definitivo scelto.
- [ ] UDID iPhone registrato e profilo Ad Hoc creato.
- [ ] GitHub Actions Secrets configurati.
- [ ] IPA firmata generata e installazione verificata su iPhone.
