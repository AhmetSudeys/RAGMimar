"""Komut satırı iskeleti."""
import pytest

from app.cli import main

pytestmark = pytest.mark.unit


def test_yardim_metni_butun_komutlari_listeler(capsys):
    with pytest.raises(SystemExit) as cikis:
        main(["--help"])
    assert cikis.value.code == 0
    yardim = capsys.readouterr().out
    for komut in ("migrate", "create-admin", "seed", "cleanup"):
        assert komut in yardim

