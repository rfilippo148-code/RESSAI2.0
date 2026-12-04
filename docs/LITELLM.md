# LiteLLM central gateway

- Pinned container: `ghcr.io/berriai/litellm:v1.108.20` (LTS release).
- Gateway admin port is bound to loopback only; inference traffic is internal on the Compose network.
- Provider credentials are stored in LiteLLM's database, encrypted with `LITELLM_SALT_KEY`. Keep that key in Infisical and never rotate it after storing credentials without following the documented re-encryption procedure.
- `LITELLM_MASTER_KEY` is an admin credential and must never be given to bots or the Flutter app. Create a separate least-privilege virtual key for the backend and store it as `LITELLM_API_KEY`.
- Initial `model_list` is empty because provider/model choices and EU processing locations have not been approved/configured. Do not add a provider unless its processing region, DPA, sub-processors and transfers have been checked.
- The backend's reservation ledger is the authoritative RESSAI budget gate. LiteLLM spend logs are a second independent usage record; they do not authorize exceeding the €30 monthly AI limit.
