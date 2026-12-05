# RESSAI — versione Web installabile (PWA)

## Obiettivo

La stessa applicazione Flutter viene compilata anche per il Web e può essere aggiunta alla schermata Home di iPhone come app Web autonoma. Questa strada non richiede Apple Developer Program, Xcode o pubblicazione sull'App Store.

## Cosa è stato predisposto nel repository

- Manifest Web con nome, icone, colori e modalità `standalone`.
- Metadati Apple per l'aggiunta alla schermata Home.
- Generazione riproducibile delle icone PNG senza dipendenze Python esterne.
- Build Flutter Web verificata dalla pipeline CI.
- Client WebSocket compatibile con browser: il browser non consente intestazioni HTTP personalizzate nel handshake WebSocket, quindi il token breve di sessione viene inviato come subprotocollo negoziato, mai nell'URL. Il backend lo valida come il token Bearer usato dai client nativi.
- CORS del backend deve essere configurato con l'origine HTTPS esatta del sito e non con wildcard.

## Installazione su iPhone (quando il sito sarà pubblicato)

1. Aprire l'indirizzo HTTPS del sito in Safari.
2. Toccare Condividi.
3. Scegliere Aggiungi alla schermata Home.
4. Se disponibile, lasciare attivo Apri come app Web.
5. Toccare Aggiungi e avviare RESSAI dalla nuova icona.

## Privacy e sicurezza

La PWA non contiene credenziali predefinite e non crea account. Ogni sessione richiede l'account RESSAI già provisionato sul backend. Tutte le API devono essere esposte esclusivamente via HTTPS e il WebSocket via WSS. Il backend deve consentire CORS soltanto per l'origine pubblicata e mantenere il controllo di sessione e autorizzazione lato server.

La distribuzione del solo frontend non rende privato l'indirizzo del sito: la riservatezza dei dati dipende dall'autenticazione e dalle autorizzazioni backend. Non pubblicare mai segreti nel bundle Web.

## Limiti da verificare

- Il browser può sospendere l'app in background; non si deve affidare alla PWA per eseguire bot o lavori continuativi sul telefono. I worker restano sul backend.
- Le notifiche push su iPhone richiedono iOS compatibile, installazione sulla schermata Home, permesso esplicito e un servizio push backend configurato; non sono dichiarate attive da questa build.
- Il sito non è ancora pubblicato: mancano un'origine HTTPS scelta, il backend remoto e la relativa configurazione CORS. Nessun provider o costo è stato selezionato automaticamente.
- Il bundle Web è un client, non una barriera di sicurezza. Tutte le operazioni sensibili restano autorizzate dal backend e gli acquisti richiedono approvazione umana.
