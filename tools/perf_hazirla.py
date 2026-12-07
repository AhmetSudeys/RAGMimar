"""NFR-01 ve NFR-02 yük testi hazırlığı (TC-PT-01, TC-PT-02).

API üzerinden 100 proje açar ve her birine "Türkçe – Tamamen Yerel" şablonunu uygular; böylece her projede
7 düğümü dolu, GEÇERLİ bir şema olur. Belirteçler ve düğüm seçimleri yalnızca yerel bir JSON dosyasına yazılır,
dosya repoya girmez (.gitignore). Katalog bundan önce sunucuda `python -m app.cli seed --perf` ile
100 bileşene tamamlanır (tools/perf_calistir.sh bunu yapar).

Yalnızca standart kütüphane kullanır; Locust konteynerinde de çalışır.
Kullanım: python tools/perf_hazirla.py http://127.0.0.1:8021 [cikti.json]
"""
import json
import sys
import urllib.request
from pathlib import Path

PROJE_SAYISI = 100
SABLON = "Türkçe – Tamamen Yerel"
KUNYE = {"name": "Yük testi", "language": "tr", "formats": ["pdf", "docx"], "doc_count": 5000, "avg_pages": 20,
         "privacy": "yüksek",
         "description": "NFR-01 ve NFR-02 yük testi için açılan, Türkçe ve yüksek gizlilikli örnek bir RAG projesi."}


def istek(taban: str, metot: str, yol: str, govde: dict | None = None):
    veri = None if govde is None else json.dumps(govde).encode()
    req = urllib.request.Request(taban + yol,  # noqa: S310
                                  data=veri, method=metot, headers={"Content-Type": "application/json"})
    # Adres komut satırından verilen kendi sunucumuzdur (http veya https).
    with urllib.request.urlopen(req, timeout=30) as yanit:  # noqa: S310
        return json.loads(yanit.read() or b"null")


def main() -> None:
    taban = sys.argv[1].rstrip("/")
    cikti = Path(sys.argv[2] if len(sys.argv) > 2 else Path(__file__).resolve().parents[1]
                 / "03_Application" / "tests" / "performance" / "belirtecler.json")
    sablon = next(s["id"] for s in istek(taban, "GET", "/api/presets") if s["name"] == SABLON)
    katalog = len(istek(taban, "GET", "/api/catalog"))
    projeler = []
    for i in range(PROJE_SAYISI):
        belirtec = istek(taban, "POST", "/api/projects", {**KUNYE, "name": f"Yük testi {i + 1:03d}"})["token"]
        sema = istek(taban, "POST", f"/api/p/{belirtec}/presets/{sablon}/apply")
        if sema["status"] != "GEÇERLİ":
            raise SystemExit(f"Şablon uygulanınca durum GEÇERLİ olmadı: {sema['status']}")
        projeler.append({"token": belirtec,
                         "nodes": {d: {"component_id": n["component_id"]} for d, n in sema["nodes"].items() if n}})
    cikti.write_text(json.dumps({"base_url": taban, "projeler": projeler}), encoding="utf-8")
    print(f"Katalogda {katalog} aktif bileşen, {len(projeler)} GEÇERLİ proje hazır. Belirteçler: {cikti}")


if __name__ == "__main__":
    main()
