from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Bot, Budget, FinanceSettings, FinancialReserve

BOT_DEFINITIONS = [
    ("VENDITE", "Vendite", "Vinted, eBay e Subito; annunci multipiattaforma, sincronizzazione disponibilità, ordini e tracking dove consentito, offerte adattive entro soglie, preparazione pacchi a cura dell'utente e resi/rimborsi con approvazione finale."),
    ("MAGAZZINO", "Magazzino", "Inventario e disponibilità; inizialmente senza ubicazioni fisiche, ricezione automatica con conferma dell'utente e segnalazione problemi con un pulsante; dopo la ricezione prepara automaticamente l'articolo, ma la pubblicazione richiede approvazione umana; gestione intelligente invenduti; sincronizzazione con Vendite; notifiche solo per problemi/interventi."),
    ("CONTABILITA", "Contabilità", "Fonti bancarie in sola lettura e documenti; ignora movimenti personali, calcola ricavi, costi, utile, liquidità, capitale investito e capitale libero al netto di riserve, spese previste e acquisti approvati; dashboard live e report mensile."),
    ("GESTORE_ACQUISTI", "Gestore Acquisti", "Confronto interattivo delle opportunità; aggiorna il budget dal capitale libero comunicato dalla Contabilità; ogni singolo acquisto richiede approvazione umana e nessun ordine o pagamento è automatico."),
    ("CERCATORE", "Cercatore", "Ricerca prodotti singoli con priorità Italia ed Europa; lotti e stock solo in fase successiva; offerte eccezionali/errori di prezzo segnalati soltanto con capitale libero confermato; opportunità premium solo con capitale libero confermato dalla Contabilità."),
    ("CONTROLLORE", "Controllore", "Verifica venditori, autenticità, frodi, annunci, pagamenti, protezione acquirente, tracking, coperture, resi e regole piattaforma; rischio basso prosegue, medio approfondisce, alto blocca, dati non verificabili sospesi."),
    ("ANALISTA", "Analista", "Costi completi, prezzi da vendite concluse e storico, domanda e concorrenza; scenari prudente/realistico/ottimistico, margini, utile netto, rendimento, rotazione e rischio; blocco acquisti in perdita e nessuna autorizzazione autonoma."),
    ("FOTOGRAFO", "Fotografo", "Produce 5–7 immagini realistiche con ambientazioni contestuali; archivia originali, intermedie e finali per prodotto/piattaforma; immagini AI aggiuntive chiaramente distinte; preserva colori, forme, marchi, difetti e condizioni; procede autonomamente solo se i controlli sono superati, altrimenti chiede nuove foto; apprendimento moderato e notifiche solo per problemi."),
    ("SEGRETERIA", "Segreteria", "Gestisce email RESSAI/marketplace/fornitori/clienti/corrieri; email ordinarie autonome, delicate con approvazione; ricevute e fatture organizzate e inviate alla Contabilità; tracking con Vendite/Magazzino; coda idempotente, registro append-only, antivirus e sandbox allegati, verifica link/mittenti/impersonificazione, quarantena; mai modificare coordinate bancarie da email; privacy, permessi minimi, backup/versionamento e notifiche solo importanti."),
    ("CONTROLLO_SISTEMA", "Controllo Sistema", "Monitoraggio H24 con Grafana/Prometheus/Loki di CPU, RAM, storage, DB, code Redis/Celery, errori, prestazioni, consumi e sicurezza; diagnosi/correzione/verifica; isolamento o pausa sicura dei bot guasti; backup separati, integrità, restore selettivo e riconciliazione; IDS; aggiornamenti testati e rollback; modifiche critiche con approvazione; notifiche solo gravi/indispensabili. Infisical per segreti, rotazione, revoca e audit."),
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
