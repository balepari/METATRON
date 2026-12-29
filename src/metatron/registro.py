"""Log del servizio: una riga JSON per evento, un file al giorno.

Uso:
    log = logging.getLogger("metatron.raccolta")
    evento(log, logging.INFO, "scansione_finita", trovati=12)
"""

import json
import logging
from datetime import UTC, datetime
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path

NOME_FILE = "metatron.log"
PAROLE_SEGRETE = ("token", "password", "segreto", "secret", "authorization")


def evento(
    log: logging.Logger,
    livello: int,
    nome: str,
    dispositivo: str | None = None,
    **dettaglio,
) -> None:
    """Registra un evento. `dispositivo` è il MAC, se l'evento ne riguarda uno."""
    log.log(livello, nome, extra={"dispositivo": dispositivo, "dettaglio": dettaglio})


def oscura(valore):
    """Nasconde i valori il cui nome fa pensare a un segreto.

    Guarda solo i nomi: un token scritto dentro un testo libero non viene visto.
    """
    if isinstance(valore, dict):
        return {
            chiave: "***"
            if any(parola in str(chiave).lower() for parola in PAROLE_SEGRETE)
            else oscura(contenuto)
            for chiave, contenuto in valore.items()
        }
    if isinstance(valore, (list, tuple)):
        return [oscura(v) for v in valore]
    return valore


class FormatoJson(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        riga = {
            "ora": datetime.fromtimestamp(record.created, UTC).isoformat(timespec="milliseconds"),
            "livello": record.levelname,
            "modulo": record.name,
            "dispositivo": getattr(record, "dispositivo", None),
            "evento": record.getMessage(),
            "dettaglio": oscura(getattr(record, "dettaglio", {})),
        }
        if record.exc_info:
            riga["errore"] = self.formatException(record.exc_info)
        # default=str: percorsi, date e reti diventano testo
        return json.dumps(riga, ensure_ascii=False, default=str)


def configura(cartella: Path, livello: str, giorni: int) -> logging.Logger:
    """Prepara il logger "metatron". Si può richiamare senza duplicare le righe."""
    cartella.mkdir(parents=True, exist_ok=True)
    gestore = TimedRotatingFileHandler(
        cartella / NOME_FILE, when="midnight", backupCount=giorni, encoding="utf-8", utc=True
    )
    gestore.setFormatter(FormatoJson())

    log = logging.getLogger("metatron")
    for vecchio in log.handlers[:]:
        log.removeHandler(vecchio)
        vecchio.close()
    log.addHandler(gestore)
    log.setLevel(livello)
    log.propagate = False
    return log
