import json
import shutil
from pathlib import Path

import pytest

from metatron.cli import main

ESEMPIO = Path(__file__).parent.parent / "config.esempio.toml"


def test_verifica(tmp_path, capsys):
    config = tmp_path / "config.toml"
    shutil.copy(ESEMPIO, config)

    assert main(["--config", str(config), "verifica"]) == 0
    assert "Configurazione valida" in capsys.readouterr().out

    [riga] = (tmp_path / "dati/log/metatron.log").read_text(encoding="utf-8").splitlines()
    assert json.loads(riga)["evento"] == "avvio"


def test_config_mancante(tmp_path, capsys):
    assert main(["--config", str(tmp_path / "assente.toml"), "verifica"]) == 2
    assert "file non trovato" in capsys.readouterr().err


def test_log_non_scrivibile(tmp_path, capsys):
    config = tmp_path / "config.toml"
    shutil.copy(ESEMPIO, config)
    (tmp_path / "dati").write_text("un file al posto della cartella", encoding="utf-8")

    assert main(["--config", str(config), "verifica"]) == 1
    assert "Impossibile scrivere il log" in capsys.readouterr().err


def test_comando_obbligatorio():
    with pytest.raises(SystemExit) as e:
        main([])
    assert e.value.code == 2
