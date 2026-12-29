import tomllib
from ipaddress import IPv4Network
from pathlib import Path

import pytest

from metatron.config import ErroreConfigurazione, carica, valida

ESEMPIO = Path(__file__).parent.parent / "config.esempio.toml"


@pytest.fixture
def dati():
    return tomllib.loads(ESEMPIO.read_text(encoding="utf-8"))


def test_esempio_valido():
    config = carica(ESEMPIO)
    assert config.rete == IPv4Network("10.1.2.0/23")
    assert config.log_giorni == 90
    assert config.database == ESEMPIO.resolve().parent / "dati/metatron.db"


@pytest.mark.parametrize(
    ("sezione", "campo", "valore"),
    [
        ("rete", "cidr", "10.1.2.5/23"),  # indirizzo di un host, non della rete
        ("rete", "cidr", "10.1.2.0"),  # manca la maschera
        ("rete", "cidr", "casa"),
        ("rete", "cidr", 10),
        ("netalertx", "url", "10.1.2.11:20212"),
        ("netalertx", "url", "http://10.1.2.11:porta"),
        ("netalertx", "timeout_s", 0),
        ("netalertx", "timeout_s", True),
        ("netalertx", "intervallo_s", "60"),
        ("database", "percorso", " "),
        ("log", "livello", "TANTO"),
        ("log", "conservazione_giorni", -1),
    ],
)
def test_valore_sbagliato(dati, sezione, campo, valore):
    dati[sezione][campo] = valore
    with pytest.raises(ErroreConfigurazione) as e:
        valida(dati, Path("."))
    assert len(e.value.errori) == 1
    assert e.value.errori[0].startswith(f"{sezione}.{campo}:")


def test_password_nell_url_rifiutata_e_non_mostrata(dati):
    dati["netalertx"]["url"] = "http://utente:segretissima@10.1.2.11"
    with pytest.raises(ErroreConfigurazione) as e:
        valida(dati, Path("."))
    assert "segretissima" not in str(e.value)


def test_errori_mostrati_tutti_insieme(dati):
    del dati["database"]
    dati["log"]["livelo"] = "INFO"
    dati["rete"] = "10.1.2.0/23"
    with pytest.raises(ErroreConfigurazione) as e:
        valida(dati, Path("."))
    assert sorted(errore.split(":")[0] for errore in e.value.errori) == [
        "database.percorso",
        "log.livelo",
        "rete",
    ]


def test_toml_rotto(tmp_path):
    file = tmp_path / "config.toml"
    file.write_text("[rete", encoding="utf-8")
    with pytest.raises(ErroreConfigurazione, match="TOML non valido"):
        carica(file)


def test_file_con_bom(tmp_path):
    file = tmp_path / "config.toml"
    file.write_text(ESEMPIO.read_text(encoding="utf-8"), encoding="utf-8-sig")
    assert carica(file).log_livello == "INFO"
