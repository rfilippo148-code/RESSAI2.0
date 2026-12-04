# LiteLLM central gateway

- Pinned container: `ghcr.io/berriai/litellm:v1.108.20` (LTS release).
- Gateway admin port is bound to loopback only; inference traffic is internal on the Compose network.
- Provider credentials are stored in LiteLLM's database, encrypted with `LITELLM_SALT_KEY`. Keep that key in Infisical and never rotate it after storing credentials without following the documented re-encryption procedure.
- `LITELLM_MASTER_KEY` is an admin credential and must never be given to bots or the Flutter app. Create a separate least-privilege virtual key for the backend and store it as `LITELLM_API_KEY`.
- Initial `model_list` is empty because provider/model choices and EU processing locations have not been approved/configured. Do not add a provider unless its processing region, DPA, sub-processors and transfers have been checked.
- The backend's reservation ledger is the authoritative RESSAI budget gate. LiteLLM spend logs are a second independent usage record; they do not authorize exceeding the €30 monthly AI limit.


## AI Manager e routing

- Tutti i bot inviano richieste al solo gateway LiteLLM; non devono chiamare provider direttamente.
- Il catalogo `AI_MODEL_ROUTES_JSON` definisce alias LiteLLM, provider, task supportati, capacità, qualità, prezzi in EUR per milione di token, limiti token e regione di trattamento.
- Il router considera soltanto modelli abilitati con regione dichiarata `eu`, capacità sufficienti, qualità minima e limiti token adeguati; tra questi seleziona il costo massimo stimato più basso.
- Prima della richiesta prenota il costo massimo stimato nel budget condiviso. Dopo la risposta contabilizza i token effettivi. Le risposte ambigue mantengono la prenotazione per riconciliazione e non vengono ritentate automaticamente con la stessa chiave.
- I fallback tra deployment devono essere configurati nel router LiteLLM con provider e modelli già verificati UE; non devono mai aggirare il budget RESSAI o approvazioni umane.
- Il catalogo è vuoto per scelta: provider e modelli specifici non sono ancora stati approvati. Nessun bot può effettuare inferenza fino alla configurazione del catalogo e di una virtual key LiteLLM dedicata.
