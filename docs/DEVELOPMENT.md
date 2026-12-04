# Sviluppo locale

Requisiti: Python 3.12+, Docker Compose, Flutter stable.

1. Copiare .env.example in .env e impostare APP_SECRET_KEY casuale di almeno 32 caratteri.
2. Avviare docker compose up -d db redis solo in locale; cambiare password prima di usare dati reali.
3. Da backend/: creare virtualenv e installare pip install -r requirements.txt. Per creare il primo proprietario, impostare BOOTSTRAP_OWNER_EMAIL e BOOTSTRAP_OWNER_PASSWORD nel file .env (password casuale, lunga e non riutilizzata) prima del seed.
4. Da backend/: alembic upgrade head per creare lo schema.
5. Da backend/: python -m app.cli per registrare i dieci bot disattivati e i due limiti di budget.
6. Da backend/: avviare API con uvicorn app.main:app --reload.
7. Worker separato per ciascun bot: celery -A app.celery_app:celery_app worker -Q bot.vendite -n vendite@%h (sostituire la coda con quella del bot da avviare). I task attuali sono soltanto un involucro di simulazione e non eseguono operazioni aziendali reali.
8. Test: pytest -q; controlli statici: ruff check --select F app tests.

È presente un primo login email/password con token breve e API protette per consultazione bot/budget e richiesta/approvazione amministrativa. Non sono ancora implementati MFA, rate limiting, revoca sessioni e audit operativo completo. Restano da completare worker, WebSocket applicativo, provider AI, integrazioni marketplace/email/pagamenti e deploy. Non considerare questi componenti disponibili o sicuri per produzione. Non esporre l'API pubblicamente finché autenticazione, autorizzazioni, TLS, rate limit e hardening non sono completati.
