"""NFR-03 ve NFR-04: 30 şemadan üretilen paketlerin sözdizimi ve gizli değer denetimi (TC-UT-70, TC-UT-71)."""
import py_compile
import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from app.codegen.generator import DOSYALAR, generate
from tests.codegen_semalari import sema_seti

pytestmark = pytest.mark.unit

SETI = sema_seti()
SATIR_SURUM = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._\-\[\]]*==[0-9][A-Za-z0-9.\-+]*$")
GIZLI_DESENLER = [
    re.compile(r"sk-[A-Za-z0-9_\-]{8,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"Bearer\s+[A-Za-z0-9._\-]{8,}"),
    re.compile(r"(?i)(api[_-]?key|token|secret)\s*[=:]\s*[\"'][^\"'\s]{4,}[\"']"),
    re.compile(r"(?i)password\s*[=:]\s*[\"']?[^\"'\s]{2,}"),
]
ORTAM_ADI = re.compile(r"\b[A-Z][A-Z0-9]*_(?:API_KEY|KEY|TOKEN|SECRET|PASSWORD|URL)\b")


def _uret(kayit, hedef: Path) -> dict[str, str]:
    dosyalar = generate(f"proje_{kayit.ad}", 1, kayit.kayitlar, kayit.params)
    assert set(dosyalar) == set(DOSYALAR)
    for ad, icerik in dosyalar.items():
        yol = hedef / ad
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_text(icerik, encoding="utf-8", newline="\n")
    return dosyalar


@pytest.mark.tc("TC-UT-70")
@pytest.mark.parametrize("kayit", SETI, ids=[s.ad for s in SETI])
def test_uretilen_kod_soz_dizimi(kayit, tmp_path):
    dosyalar = _uret(kayit, tmp_path)
    for ad in dosyalar:
        if ad.endswith(".py"):
            py_compile.compile(str(tmp_path / ad), doraise=True)
    ruff = subprocess.run([sys.executable, "-m", "ruff", "check", "--select", "E9,F63,F7,F82", "--no-cache",  # noqa: S603
                           str(tmp_path)], capture_output=True, text=True, check=False)
    assert ruff.returncode == 0, ruff.stdout + ruff.stderr

    yapi = yaml.safe_load(dosyalar["config.yaml"])
    assert isinstance(yapi, dict)
    for satir in dosyalar["requirements.txt"].splitlines():
        assert SATIR_SURUM.match(satir), f"requirements.txt satırı ad==sürüm değil: {satir!r}"
    assert len(re.findall(r"^```mermaid\s*$", dosyalar["README.md"], re.M)) == 1


@pytest.mark.tc("TC-UT-71")
@pytest.mark.parametrize("kayit", SETI, ids=[s.ad for s in SETI])
def test_gizli_deger_yok(kayit, tmp_path):
    dosyalar = _uret(kayit, tmp_path)
    for ad, icerik in dosyalar.items():
        for desen in GIZLI_DESENLER:
            assert not desen.search(icerik), f"{ad}: {desen.pattern}"
        if ad.endswith(".py"):
            for satir in icerik.splitlines():
                if ORTAM_ADI.search(satir) and not satir.lstrip().startswith("#"):
                    assert "os.environ" in satir, f"{ad}: {satir.strip()}"
    for satir in dosyalar["Dockerfile"].splitlines():
        if satir.strip().upper().startswith("ENV "):
            assert not ORTAM_ADI.search(satir), f"Dockerfile ENV ile gizli değer: {satir}"
    for satir in dosyalar[".env.example"].splitlines():
        if satir.strip() and not satir.lstrip().startswith("#"):
            ad, ayirac, deger = satir.partition("=")
            assert ayirac and deger.strip() == "", f".env.example değeri dolu: {satir}"
