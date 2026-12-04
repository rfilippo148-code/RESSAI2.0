# Sviluppo locale

Requisiti: Python 3.12+, Docker Compose, Flutter stable.

1. Copiare .env.example in .env e impostare APP_SECRET_KEY casuale di almeno 32 caratteri.
2. Avviare docker compose up -d db redis solo in locale; cambiare password prima di usare dati reali.
3. Da backend/: creare virtualenv e installare pip install -r requirements.txt.
4. Da backend/: alembic upgrade head per creare lo schema.
5. Da backend/: python -m app.cli per registrare i dieci bot disattivati e i due limiti di budget.
6. Da backend/: uvicorn app.main:app --reload.
7. Test: pytest -q; controlli statici: ruff check --select F app tests.

La fondazione non include ancora login completo, MFA, autorizzazioni endpoint, worker, WebSocket applicativo, provider AI, integrazioni marketplace/email/pagamenti o deploy. Non considerare questi componenti disponibili o sicuri per produzione. Non esporre l'API pubblicamente finché autenticazione, autorizzazioni, TLS, rate limit e hardening non sono completati.
