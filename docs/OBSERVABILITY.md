# Osservabilità RESSAI

Lo stack scelto Grafana/Prometheus/Loki è fornito dal profilo monitoring. Prometheus raccoglie metriche API, code Celery, consumi AI, budget, capitale, bot, PostgreSQL, Redis e host. Grafana fornisce una dashboard iniziale; Loki conserva log per 30 giorni. Le porte amministrative sono vincolate a loopback. In produzione bloccare `/metrics` dal reverse proxy pubblico, mantenere Grafana/Prometheus/Loki nella rete privata e collocare host e volumi in UE.

## Metriche API

L'endpoint interno `/metrics` espone richieste HTTP, latenza, profondità delle code, limiti/spese/prenotazioni mensili, capitale commerciale libero e stato dei bot. Prometheus raccoglie inoltre metriche LiteLLM, PostgreSQL, Redis e host.

## Log

Alloy legge i log JSON Docker da `/var/lib/docker/containers` su host Linux e li invia a Loki. Non registrare password, token, prompt completi, dati bancari o allegati. Loki mantiene 30 giorni; Prometheus 15 giorni.

## Accesso e dati

Grafana e Prometheus sono esposti soltanto su loopback nel Compose locale. In produzione usare rete privata, autenticazione forte e segreti Infisical. Host, volumi, backup e telemetria devono restare nell'UE. Le immagini sono versionate e non usano il tag mobile `latest`; aggiornare con test e rollback.
