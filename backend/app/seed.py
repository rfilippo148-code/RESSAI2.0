from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Bot, Budget

BOT_DEFINITIONS = [
    ("VENDITE", "Vendite", "Gestione assistita vendite e ordini."),
    ("MAGAZZINO", "Magazzino", "Inventario, disponibilità e spedizioni."),
    ("CONTABILITA", "Contabilità", "Entrate, uscite, riserve e report."),
    ("GESTORE_ACQUISTI", "Gestore Acquisti", "Richieste e budget; ogni acquisto richiede approvazione umana."),
    ("CERCATORE", "Cercatore", "Ricerca prodotti con priorità Italia ed Europa; inizialmente singoli prodotti."),
    ("CONTROLLORE", "Controllore", "Verifica venditori, frodi, provenienza e rischi."),
    ("ANALISTA", "Analista", "Prezzi, margini, costi e convenienza."),
    ("FOTOGRAFO", "Fotografo", "Foto, schede prodotto e bozze di annunci."),
    ("SEGRETERIA", "Segreteria", "Bozze email, ricevute, tracking, quarantena e idempotenza."),
    ("CONTROLLO_SISTEMA", "Controllo Sistema", "Monitoraggio, anomalie, backup e ripristino."),
]

async def seed_initial_configuration(session: AsyncSession) -> None:
    known = set((await session.scalars(select(Bot.code))).all())
    for code, name, description in BOT_DEFINITIONS:
        if code not in known:
            session.add(Bot(code=code, name=name, description=description, status="inactive", enabled=False))
    budgets = {"ai_monthly": Decimal("30.00"), "infrastructure_monthly": Decimal("20.00")}
    known_budgets = set((await session.scalars(select(Budget.category))).all())
    for category, amount in budgets.items():
        if category not in known_budgets:
            session.add(Budget(category=category, limit_eur=amount, spent_eur=Decimal("0"), requires_owner_approval=True))
    await session.commit()
