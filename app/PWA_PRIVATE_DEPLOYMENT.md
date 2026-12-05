# RESSAI PWA — pubblicazione privata

## Stato

- Flutter Web e Backend CI sono risultati superati sul commit `822fe4b5b5caf4a363e492dc9080dfc4b9b3183f`.
- La build PWA viene generata come artefatto GitHub Actions.
- È presente una configurazione Cloudflare Workers Static Assets (`app/wrangler.jsonc`).
- Il workflow di deploy è predisposto, ma resta intenzionalmente bloccato finché non sono configurati e verificati Cloudflare Access e i segreti GitHub.
- Il frontend non è ancora pubblicato.
- Il backend FastAPI non è ancora distribuito su un server HTTPS con PostgreSQL e Redis gestiti.

## 1. Creare il Worker iniziale

Nel pannello Cloudflare:
1. Aprire **Workers & Pages**.
2. Selezionare **Create application** e poi **Create Worker**.
3. Scegliere il template **Hello World**.
4. Assegnare esattamente il nome `ressai-private` e fare Deploy.
5. Annotare l'indirizzo assegnato, nel formato `ressai-private.<sottodominio-account>.workers.dev`.

Il Worker iniziale contiene soltanto la pagina di prova, non dati o funzioni RESSAI. Serve a rendere disponibile l'hostname prima di applicare il gateway. Completare subito il passaggio seguente, prima di distribuire il frontend RESSAI.

## 2. Proteggere l'hostname con Cloudflare Access

1. Aprire **Zero Trust** → **Access** → **Applications**.
2. Selezionare **Add an application** → **Self-hosted**.
3. Inserire l'hostname completo del Worker, senza `https://` e senza percorsi.
4. Creare una policy con azione **Allow** e criterio **Emails** contenente esclusivamente l'indirizzo email del proprietario.
5. Usare **One-time PIN** come metodo di autenticazione email, se richiesto.
6. Salvare la configurazione.
7. Aprire l'hostname in una finestra privata: deve chiedere autenticazione. Verificare che l'email autorizzata entri e che un altro indirizzo non sia ammesso.

Non impostare una policy Allow generica, un dominio email intero o l'accesso pubblico. L'hostname `workers.dev` è pubblico per impostazione predefinita: Access è il livello che lo rende riservato.

## 3. Collegare GitHub a Cloudflare

Nel pannello Cloudflare creare un API Token personalizzato con il permesso minimo necessario per distribuire Workers (Account → Workers Scripts → Edit) e copiare l'Account ID dalla pagina Overview dell'account. Non inviare token o ID in chat.

Nel repository GitHub `rfilippo148-code/RESSAI2.0`:
1. Aprire **Settings** → **Secrets and variables** → **Actions**.
2. Creare il repository secret `CLOUDFLARE_API_TOKEN` con il token appena creato.
3. Creare il repository secret `CLOUDFLARE_ACCOUNT_ID` con l'Account ID.
4. In **Variables**, creare `CLOUDFLARE_ACCESS_CONFIGURED` con valore `true`, ma soltanto dopo aver completato e testato il gateway Access.

Il workflow Flutter CI continua a verificare la PWA. Il workflow separato `.github/workflows/deploy-private-pwa.yml` ricostruisce il frontend e lo distribuisce tramite `app/wrangler.jsonc` solo quando la variabile `CLOUDFLARE_ACCESS_CONFIGURED` vale `true`. Per questo motivo non impostare la variabile prima di aver creato e testato la policy Access e prima di aver salvato entrambi i secret GitHub.

## 4. Backend separato

La PWA statica non ospita il backend Python. Per usare RESSAI realmente serve un host HTTPS per FastAPI, un PostgreSQL gestito e Redis gestito con TLS. Occorrono inoltre:
- `APP_SECRET_KEY` casuale e robusta;
- `APP_ENV=production` e `APP_DEBUG=false`;
- `CORS_ORIGINS` limitato all'origine esatta della PWA;
- URL API HTTPS e WebSocket WSS;
- backup e monitoraggio.

Non pubblicare porte di PostgreSQL, Redis o servizi amministrativi. La scelta del provider backend e dei relativi costi deve essere approvata prima di attivare un servizio. Non usare il capitale destinato agli acquisti per coprire questi costi senza autorizzazione.

## 5. Installazione su iPhone

Solo dopo aver pubblicato frontend e backend:
1. Aprire l'hostname HTTPS in Safari e superare Cloudflare Access.
2. Accedere a RESSAI con le credenziali applicative.
3. Toccare Condividi → Aggiungi alla schermata Home.
4. Attivare, se proposto, Apri come app Web e confermare.
5. Verificare login, dashboard, API e WebSocket.

## Sicurezza e limiti

- Un hostname difficile da indovinare non è privato: serve Access.
- Il gateway protegge la pagina; il backend deve comunque autorizzare ogni singola richiesta.
- Per RESSAI con WebSocket va usata la protezione Access basata sull'hostname: la protezione Worker-level non supporta attualmente gli upgrade WebSocket.
- iOS può sospendere una PWA in background: i bot e i processi devono funzionare sul server, non sul telefono.
- La pubblicazione non abilita ordini, pagamenti o acquisti reali.
- Non inviare password, codici OTP o API token in chat.

## Riferimenti ufficiali

- [Cloudflare Workers Static Assets](https://developers.cloudflare.com/workers/static-assets/)
- [Cloudflare Access per hostname Workers](https://developers.cloudflare.com/workers/configuration/cloudflare-access/)
- [workers.dev e protezione Access](https://developers.cloudflare.com/workers/configuration/routing/workers-dev/)
- [Deploy Workers con GitHub Actions](https://developers.cloudflare.com/workers/ci-cd/external-cicd/github-actions/)
- [Flutter Web deployment](https://docs.flutter.dev/deployment/web)
