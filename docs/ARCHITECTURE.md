# Architettura

Flutter è il client e non contiene segreti né autorizzazioni. FastAPI espone API versionate; PostgreSQL è fonte di verità; Redis è solo cache/coordinamento. Worker e integrazioni saranno moduli separati con timeout, retry limitati, idempotenza e dead-letter queue.

## Flusso acquisti
Cercatore → Controllore → Analista → Gestore Acquisti → richiesta pendente → approvazione umana esplicita → eventuale integrazione separata. Approvazione vincolata a venditore, articolo, quantità, prezzo massimo, spese, valuta e scadenza. Variazioni sostanziali richiedono nuova approvazione. Nessun pagamento o ordine è implementato qui.

## Bot
Vendite; Magazzino; Contabilità; Gestore Acquisti; Cercatore; Controllore; Analista; Fotografo; Segreteria; Controllo Sistema. Sono ruoli registrabili, non agenti già autonomi. Tutti iniziano disattivati.

## Finanza
AI 30 EUR/mese; infrastruttura 20 EUR/mese; capitale commerciale 500 EUR, separato. Disponibile = liquidità verificata - riserve - spese previste - impegni approvati. Nessun aumento o trasferimento automatico.

## Rilascio
Sviluppo → test → simulazione minima 14 giorni → rapporto → approvazione finale → attivazione progressiva. Monitoraggio intensivo 60 giorni dal go-live.
