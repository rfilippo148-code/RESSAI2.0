# RESSAI PWA — pubblicazione privata e installazione

## Stato verificato

- La compilazione Flutter Web è passata nella CI.
- L'artefatto `ressai-pwa-web` è stato generato dal commit `e2641fe2eb8d17312bed58ded805c116c309827f`.
- La build è stata corretta per essere pubblicata alla radice di un host HTTPS (base path `/`).
- Il frontend non è ancora pubblicato e non esiste ancora un indirizzo HTTPS di produzione.
- Il backend non è ancora distribuito su un server pubblico HTTPS con PostgreSQL e Redis gestiti.
- Nessun dominio è stato acquistato o collegato; nessun servizio esterno è stato autorizzato.

## Che cosa significa "privato"

Un dominio o hostname non diventa privato perché è difficile da indovinare. Per rendere RESSAI accessibile soltanto al proprietario servono due livelli:

1. **Accesso al sito:** un gateway di identità davanti al frontend, con policy che consenta soltanto l'indirizzo email autorizzato. Cloudflare Access è una possibile soluzione; la sua attivazione richiede un account Cloudflare e la configurazione dal relativo pannello.
2. **Accesso ai dati e alle funzioni:** il login RESSAI, i token brevi, i controlli di ruolo e le autorizzazioni già presenti nel backend. Il frontend non deve mai contenere password, chiavi o segreti.

L'URL può essere tecnicamente raggiungibile da Internet, ma il gateway deve impedire di caricare l'applicazione a chi non è autorizzato. Non inserire mai un indirizzo email o un token personale nel codice del repository.

## Percorso di pubblicazione senza acquistare un dominio

È possibile usare un hostname assegnato dal provider invece di acquistare subito un dominio. Per esempio, Cloudflare Workers può assegnare un hostname `workers.dev`; Cloudflare Access documenta la protezione di hostname Workers, inclusi quelli `workers.dev`. Questa è soltanto un'opzione tecnica, non un account creato o un provider già scelto.

Prima della pubblicazione:
- creare/approvare l'account del provider;
- abilitare l'hostname HTTPS;
- creare una policy Access che ammetta unicamente l'email del proprietario;
- verificare che l'hostname non abbia percorsi alternativi pubblici;
- non pubblicare l'API backend insieme ai file statici.

## Backend e collegamento

L'API richiede un endpoint HTTPS stabile. Redis in produzione deve usare TLS; PostgreSQL deve essere remoto e con credenziali dedicate; `APP_SECRET_KEY` deve essere casuale e di almeno 32 caratteri; `CORS_ORIGINS` deve contenere soltanto l'origine HTTPS esatta della PWA, senza wildcard. Il backend deve essere avviato con `APP_ENV=production` e `APP_DEBUG=false`.

Quando il backend sarà pubblicato, il suo indirizzo HTTPS va inserito nella schermata di accesso RESSAI come URL del server. Il client Web usa WSS per gli aggiornamenti in tempo reale. Non esporre Redis, PostgreSQL, LiteLLM o porte amministrative su Internet.

Il backend attuale contiene controlli di produzione che impediscono l'avvio se mancano configurazioni sicure. Non disabilitarli per facilitare il deploy. La scelta di hosting/database/Redis e la verifica della localizzazione UE restano da approvare prima di inserire credenziali.

## Installazione su iPhone

Dopo che frontend e backend sono effettivamente online:
1. Aprire l'hostname HTTPS in Safari e superare il gateway di accesso.
2. Accedere a RESSAI con le credenziali applicative.
3. Toccare Condividi → Aggiungi alla schermata Home.
4. Attivare, se proposto, Apri come app Web e confermare.
5. Aprire l'icona RESSAI e verificare login, dashboard, API e WebSocket.

## Limiti

- Il gateway protegge la pagina; il backend deve comunque autorizzare ogni singola richiesta.
- L'app Web può essere sospesa da iOS in background: i bot e i worker devono funzionare sul server, non sul telefono.
- Le notifiche push non sono incluse in questa fase.
- La pubblicazione non abilita ordini, pagamenti o acquisti reali.
- Non è possibile completare l'attivazione del dominio/gateway o il deploy del backend senza l'account del provider, l'autorizzazione del proprietario e i segreti di deploy. Non inviare password o token in chat.

## Riferimenti tecnici

- Cloudflare Pages Git integration: https://developers.cloudflare.com/pages/get-started/git-integration/
- Cloudflare Access per hostname Workers: https://developers.cloudflare.com/workers/configuration/cloudflare-access/
- Flutter Web deployment: https://docs.flutter.dev/deployment/web
