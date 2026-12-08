"""Teslim kontrol listesi: GELISTIRME.md bölüm 12'deki her teslim dosyasının doğru adla ve doğru klasörde
olup olmadığına bakar.

Kullanım: py -3.11 tools/teslim_kontrol.py
Eksik veya yanlış yerdeki dosyaları listeler. Bütün zorunlu dosyalar varsa 0, yoksa 1 ile çıkar.
"""
import subprocess
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]

# (yol, açıklama). Yol klasörse sonu / ile biter ve içi boş olmamalıdır.
TESLIMLER = [
    ("02_Test_Planning/Software_Test_Plan.pdf", "Yazılım test planı"),
    ("02_Test_Planning/Test_Design.pdf", "Test tasarımı"),
    ("02_Test_Planning/Risk_Analysis.xlsx", "Risk analizi"),
    ("02_Test_Planning/Test_Cases.xlsx", "Test case'ler"),
    ("02_Test_Planning/Traceability_Matrix.xlsx", "İzlenebilirlik matrisi"),
    ("02_Test_Planning/Test_Data/", "Test verisi"),
    ("03_Application/src/backend/", "Backend kaynak kodu"),
    ("03_Application/src/frontend/", "Frontend kaynak kodu"),
    ("03_Application/tests/", "Otomatik testler"),
    ("03_Application/docker-compose.yml", "Çalıştırma yapılandırması"),
    ("03_Application/.env.example", "Ortam değişkenleri örneği"),
    ("README.md", "Kök README"),
    ("04_Static_Verification/Code_Review_Report.pdf", "Kod inceleme raporu"),
    ("04_Static_Verification/Static_Analysis_Report.pdf", "Statik analiz raporu"),
    ("05_Dynamic_Testing/Unit_Test_Report.pdf", "Birim test raporu"),
    ("05_Dynamic_Testing/Integration_Test_Report.pdf", "Entegrasyon test raporu"),
    ("05_Dynamic_Testing/System_Test_Report.pdf", "Sistem test raporu"),
    ("05_Dynamic_Testing/Coverage_Report/", "Kapsam raporu"),
    ("06_Validation/UAT_Report.pdf", "UAT raporu"),
    ("07_Defect_Management/Bug_Report.xlsx", "Hata kayıtları"),
    ("07_Defect_Management/Change_Request.pdf", "Değişiklik talebi"),
    ("07_Defect_Management/Regression_Test_Report.pdf", "Regresyon test raporu"),
    ("08_Final_Assessment/Quality_Metrics_Report.pdf", "Kalite metrikleri"),
    ("08_Final_Assessment/VV_Summary_Report.pdf", "V&V özeti"),
    ("08_Final_Assessment/Individual_Contributions_Ahmet.pdf", "Bireysel katkı, Ahmet Sudeys Soylu"),
    ("08_Final_Assessment/Individual_Contributions_Hakan.pdf", "Bireysel katkı, Hakan İslam Özdoğan"),
    ("08_Final_Assessment/AI_Usage_Declaration.pdf", "Yapay zeka kullanım beyanı"),
    (".github/workflows/", "CI yapılandırması"),
]
YASAK = [".env", "03_Application/.env"]


def var_mi(yol: str) -> bool:
    hedef = KOK / yol
    if yol.endswith("/"):
        return hedef.is_dir() and any(hedef.iterdir())
    return hedef.is_file() and hedef.stat().st_size > 0


def benzerini_bul(yol: str) -> list[str]:
    """Aynı adlı dosya başka klasördeyse ya da harf büyüklüğü farklıysa gösterir."""
    ad = Path(yol.rstrip("/")).name.lower()
    return sorted(str(p.relative_to(KOK)).replace("\\", "/") for p in KOK.rglob("*")
                  if p.name.lower() == ad and ".git" not in p.parts and "node_modules" not in p.parts
                  and str(p.relative_to(KOK)).replace("\\", "/") != yol.rstrip("/"))


def git_takip_ediyor_mu(yol: str) -> bool:
    cikti = subprocess.run(["git", "ls-files", "--error-unmatch", yol], cwd=KOK, capture_output=True)
    return cikti.returncode == 0


def main() -> int:
    eksikler = []
    for yol, aciklama in TESLIMLER:
        if var_mi(yol):
            print(f"  var    {yol}")
            continue
        benzer = benzerini_bul(yol)
        not_ = f"; başka yerde: {', '.join(benzer)}" if benzer else ""
        print(f"  EKSİK  {yol}  ({aciklama}{not_})")
        eksikler.append(yol)
    sizanlar = [y for y in YASAK if git_takip_ediyor_mu(y)]
    for y in sizanlar:
        print(f"  YASAK  {y} repoda takip ediliyor")
    print(f"\n{len(TESLIMLER) - len(eksikler)}/{len(TESLIMLER)} teslim dosyası yerinde.")
    if eksikler:
        print("Eksik: " + ", ".join(eksikler))
    return 1 if eksikler or sizanlar else 0


if __name__ == "__main__":
    sys.exit(main())
