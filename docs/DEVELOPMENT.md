# Sviluppo locale

Requisiti: Python 3.12+, Docker Compose, Flutter stable.

1. Copiare .env.example in .env e impostare APP_SECRET_KEY casuale di almeno 32 caratteri.
2. Avviare docker compose up -d db redis solo in locale; cambiare password prima di usare dati reali.
3. Da backend/: creare virtualenv e installare pip install -r requirements.txt.
4. Avviare API: uvicorn app.main:app --reload.
5. Test: pytest -q; lint: ruff check app tests.

La fondazione non include ancora login completo, MFA, autorizzazioni endpoint, migrazioni verificate, worker, WebSocket applicativo, provider AI, integrazioni marketplace/email/pagamenti o deploy. Non considerare questi componenti disponibili o sicuri per produzione.
