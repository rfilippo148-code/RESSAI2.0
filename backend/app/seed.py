from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Bot, Budget, FinanceSettings, FinancialReserve

BOT_DEFINITIONS = [
    ("VENDITE", "Vendite", "Vinted, eBay e Subito; annunci multipiattaforma, sincronizzazione disponibilità, ordini e tracking dove consentito, offerte adattive entro soglie, preparazione pacchi a cura dell'utente e resi/rimborsi con approvazione finale."),
    ("MAGAZZINO", "Magazzino", "Inventario e disponibilità; inizialmente senza ubicazioni fisiche, ricezione automatica con conferma dell'utente e segnalazione problemi con un pulsante; sincronizzazione con Vendite."),
    ("CONTABILITA", "Contabilità", "Fonti bancarie in sola lettura e documenti; ignora movimenti personali, calcola ricavi, costi, utile, liquidità, capitale investito e capitale libero al netto di riserve, spese previste e acquisti approvati; dashboard live e report mensile."),
    ("GESTORE_ACQUISTI", "Gestore Acquisti", "Confronto interattivo delle opportunità; aggiorna il budget dal capitale libero comunicato dalla Contabilità; ogni singolo acquisto richiede approvazione umana e nessun ordine o pagamento è automatico."),
    ("CERCATORE", "Cercatore", "Ricerca prodotti singoli con priorità Italia ed Europa; lotti e stock solo in fase successiva; opportunità premium solo con capitale libero confermato dalla Contabilità."),
    ("CONTROLLORE", "Controllore", "Verifica venditori, autenticità, frodi, annunci, pagamenti, protezione acquirente, tracking, coperture, resi e regole piattaforma; rischio basso prosegue, medio approfondisce, alto blocca, dati non verificabili sospesi."),
    ("ANALISTA", "Analista", "Costi completi, prezzi da vendite concluse e storico, domanda e concorrenza; scenari prudente/realistico/ottimistico, margini, utile netto, rendimento, rotazione e rischio; blocco acquisti in perdita e nessuna autorizzazione autonoma."),
    ("FOTOGRAFO", "Fotografo", "Isola il soggetto e crea ambientazioni contestuali realistiche; preserva colori, forme, marchi e condizioni, senza falsificare difetti o stato del prodotto."),
    ("SEGRETERIA", "Segreteria", "Bozze e comunicazioni, ricevute e tracking; coda idempotente, registro append-only, antivirus e sandbox allegati, verifica link e mittenti, quarantena e approvazioni per messaggi delicati."),
    ("CONTROLLO_SISTEMA", "Controllo Sistema", "Monitoraggio H24, diagnosi e recupero verificati, pausa/isolamento sicuro, backup e restore, sicurezza/IDS, coerenza tra approvazioni, ordini, magazzino e contabilità, test aggiornamenti e rollback, audit e notifiche critiche."),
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
    if await session.get(FinanceSettings, "commercial") is None:
        session.add(FinanceSettings(id="commercial", initial_capital_eur=Decimal("500.00")))
    known_reserves = set((await session.scalars(select(FinancialReserve.category))).all())
    for category in ("tax", "safety", "growth"):
        if category not in known_reserves:
            session.add(FinancialReserve(category=category, amount_eur=Decimal("0.00"), active=True))
    await session.commit()
