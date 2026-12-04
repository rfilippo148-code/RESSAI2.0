from celery import shared_task
from app.queues import BOT_QUEUE_BY_CODE

def _simulation_only(bot_code: str, correlation_id: str) -> dict[str, str]:
    if bot_code not in BOT_QUEUE_BY_CODE:
        raise ValueError("Codice bot non riconosciuto.")
    if not correlation_id or len(correlation_id) > 64:
        raise ValueError("Correlation ID mancante o non valido.")
    # This foundation deliberately performs no external side effects.
    return {
        "bot_code": bot_code,
        "status": "simulation_scaffold_only",
        "correlation_id": correlation_id,
        "detail": "Business workflow not implemented; no external action was performed.",
    }

@shared_task(name="ressai.bots.vendite.cycle", acks_late=True)
def vendite_cycle(correlation_id: str, simulation: bool = True):
    if simulation is not True:
        raise ValueError("Le attività reali sono disabilitate.")
    return _simulation_only("VENDITE", correlation_id)

@shared_task(name="ressai.bots.magazzino.cycle", acks_late=True)
def magazzino_cycle(correlation_id: str, simulation: bool = True):
    if simulation is not True:
        raise ValueError("Le attività reali sono disabilitate.")
    return _simulation_only("MAGAZZINO", correlation_id)

@shared_task(name="ressai.bots.contabilita.cycle", acks_late=True)
def contabilita_cycle(correlation_id: str, simulation: bool = True):
    if simulation is not True:
        raise ValueError("Le attività reali sono disabilitate.")
    return _simulation_only("CONTABILITA", correlation_id)

@shared_task(name="ressai.bots.gestore_acquisti.cycle", acks_late=True)
def gestore_acquisti_cycle(correlation_id: str, simulation: bool = True):
    if simulation is not True:
        raise ValueError("Le attività reali sono disabilitate.")
    return _simulation_only("GESTORE_ACQUISTI", correlation_id)

@shared_task(name="ressai.bots.cercatore.cycle", acks_late=True)
def cercatore_cycle(correlation_id: str, simulation: bool = True):
    if simulation is not True:
        raise ValueError("Le attività reali sono disabilitate.")
    return _simulation_only("CERCATORE", correlation_id)

@shared_task(name="ressai.bots.controllore.cycle", acks_late=True)
def controllore_cycle(correlation_id: str, simulation: bool = True):
    if simulation is not True:
        raise ValueError("Le attività reali sono disabilitate.")
    return _simulation_only("CONTROLLORE", correlation_id)

@shared_task(name="ressai.bots.analista.cycle", acks_late=True)
def analista_cycle(correlation_id: str, simulation: bool = True):
    if simulation is not True:
        raise ValueError("Le attività reali sono disabilitate.")
    return _simulation_only("ANALISTA", correlation_id)

@shared_task(name="ressai.bots.fotografo.cycle", acks_late=True)
def fotografo_cycle(correlation_id: str, simulation: bool = True):
    if simulation is not True:
        raise ValueError("Le attività reali sono disabilitate.")
    return _simulation_only("FOTOGRAFO", correlation_id)

@shared_task(name="ressai.bots.segreteria.cycle", acks_late=True)
def segreteria_cycle(correlation_id: str, simulation: bool = True):
    if simulation is not True:
        raise ValueError("Le attività reali sono disabilitate.")
    return _simulation_only("SEGRETERIA", correlation_id)

@shared_task(name="ressai.bots.controllo_sistema.cycle", acks_late=True)
def controllo_sistema_cycle(correlation_id: str, simulation: bool = True):
    if simulation is not True:
        raise ValueError("Le attività reali sono disabilitate.")
    return _simulation_only("CONTROLLO_SISTEMA", correlation_id)
