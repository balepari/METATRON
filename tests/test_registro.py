import json
import logging

from metatron import registro


def leggi(cartella):
    testo = (cartella / registro.NOME_FILE).read_text(encoding="utf-8")
    return [json.loads(riga) for riga in testo.splitlines()]


def test_riga_completa(tmp_path):
    log = registro.configura(tmp_path, "INFO", 90)
    registro.evento(log, logging.INFO, "prova", dispositivo="aa:bb:cc:dd:ee:ff", stato="GIÙ")

    [riga] = leggi(tmp_path)
    assert riga.pop("ora").endswith("+00:00")
    assert riga == {
        "livello": "INFO",
        "modulo": "metatron",
        "dispositivo": "aa:bb:cc:dd:ee:ff",
        "evento": "prova",
        "dettaglio": {"stato": "GIÙ"},
    }


def test_segreti_oscurati(tmp_path):
    log = registro.configura(tmp_path, "INFO", 90)
    registro.evento(log, logging.INFO, "prova", api_token="abc", dati=[{"Password": "xyz"}])

    [riga] = leggi(tmp_path)
    assert riga["dettaglio"] == {"api_token": "***", "dati": [{"Password": "***"}]}


def test_livello_e_nessun_doppione(tmp_path):
    registro.configura(tmp_path, "INFO", 90)
    log = registro.configura(tmp_path, "WARNING", 90)
    registro.evento(log, logging.INFO, "ignorato")
    registro.evento(log, logging.ERROR, "scritto")

    assert [r["evento"] for r in leggi(tmp_path)] == ["scritto"]


def test_errore_su_una_sola_riga(tmp_path):
    log = registro.configura(tmp_path, "INFO", 90)
    try:
        raise ValueError("guasto")
    except ValueError:
        log.exception("imprevisto")

    [riga] = leggi(tmp_path)
    assert "ValueError: guasto" in riga["errore"]
