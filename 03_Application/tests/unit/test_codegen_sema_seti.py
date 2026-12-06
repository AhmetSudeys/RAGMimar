"""NFR-03 şema setinin kuralları (nfr03_sema_seti.md). Generator gerektirmez."""
import pytest

from tests.codegen_semalari import kapsam, sema_seti, sema_seti_denetle

pytestmark = pytest.mark.unit


def test_sema_seti_kosullari_saglaniyor():
    seti = sema_seti()
    sema_seti_denetle(seti)
    print("Bileşen kapsamı:", kapsam(seti))


def test_sema_seti_belirlenimci_ve_sablonlar_basta():
    a, b = sema_seti(), sema_seti()
    assert [s.anahtar for s in a] == [s.anahtar for s in b]
    sablon = a[1]
    assert (sablon.kunye.language, sablon.kunye.privacy) == ("en", "düşük")
    assert a[0].kunye.privacy == "yüksek" and a[2].kunye.formats == {"txt", "md"}
