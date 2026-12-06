"""AC-08.2: hazır şablonlardan üretilen paketlerin Dockerfile'ı hatasız imaj oluşturur (TC-ST-20).

tools/uretilen_kod_docker_dogrula betiğini çalıştırır; çıktılar 05_Dynamic_Testing/kanit/docker_build_*.txt.
Uzun sürer ve Docker ister: yalnızca `pytest -m slow tests/system/test_docker_build.py` ile çalıştırılır.
"""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = [pytest.mark.system, pytest.mark.slow]

REPO = Path(__file__).resolve().parents[3]


@pytest.mark.tc("TC-ST-20")
def test_uretilen_kod_docker_build():
    if shutil.which("docker") is None:
        pytest.skip("docker bulunamadı")
    if sys.platform == "win32":
        betik = REPO / "tools" / "uretilen_kod_docker_dogrula.ps1"
        komut = ["powershell", "-ExecutionPolicy", "Bypass", "-File", str(betik), "-Python", sys.executable]
    else:
        komut = ["sh", str(REPO / "tools" / "uretilen_kod_docker_dogrula.sh")]
    sonuc = subprocess.run(komut, cwd=REPO, capture_output=True, text=True, timeout=3600, check=False)  # noqa: S603
    assert sonuc.returncode == 0, sonuc.stdout + sonuc.stderr
