"""Yük testleri: NFR-01 (TC-PT-01) ve NFR-02 (TC-PT-02).

Projeler önce tools/perf_hazirla.py ile açılır; belirteçler belirtecler.json dosyasından okunur (repoya girmez).
Her sanal kullanıcı kendi projesinde çalışır, istekler arasında 1 sn bekler. Locust kapanırken p95 ve hata
oranını eşiklerle karşılaştırır, GEÇTİ veya KALDI yazar ve çıkış kodunu buna göre verir.

  locust -f locustfile.py SemaKaydiKullanicisi -u 20 -r 20 -t 5m --headless   (NFR-01)
  locust -f locustfile.py KodUretimKullanicisi -u 20 -r 20 -t 5m --headless   (NFR-02)
Asıl çalıştırma: tools/perf_calistir.sh
"""
import itertools
import json
import os
import random
from pathlib import Path

from locust import HttpUser, constant, events, task

VERI = json.loads(Path(os.environ.get("PERF_BELIRTECLER", Path(__file__).with_name("belirtecler.json")))
                  .read_text(encoding="utf-8"))
_sira = itertools.cycle(VERI["projeler"])

SEMA = "PUT /api/p/[belirtec]/schema"
URET = "POST /api/p/[belirtec]/generate"
INDIR = "GET /api/p/[belirtec]/download"
P95_ESIK_MS = {SEMA: 500, URET: 2000, INDIR: 2000}  # NFR-01, NFR-02
HATA_ORANI_ESIK = 0.01  # NFR-01


class _ProjeKullanicisi(HttpUser):
    abstract = True
    host = VERI["base_url"]
    wait_time = constant(1)

    def on_start(self) -> None:
        self.proje = next(_sira)
        self.yol = f"/api/p/{self.proje['token']}"


class SemaKaydiKullanicisi(_ProjeKullanicisi):
    """NFR-01: uyumluluk doğrulamasını tetikleyen şema kaydı. Parametre değiştiği için her kayıt yeni sürümdür."""

    @task
    def sema_kaydet(self) -> None:
        params = {"chunk_size": 512, "chunk_overlap": random.randint(0, 100), "top_k": random.randint(1, 10)}  # noqa: S311
        self.client.put(f"{self.yol}/schema", json={"nodes": self.proje["nodes"], "params": params}, name=SEMA)


class KodUretimKullanicisi(_ProjeKullanicisi):
    """NFR-02: 7 düğümü dolu şemadan kod üretimi ve ZIP indirme."""

    @task
    def uret_ve_indir(self) -> None:
        self.client.post(f"{self.yol}/generate", name=URET)
        self.client.get(f"{self.yol}/download", name=INDIR)


@events.quitting.add_listener
def _degerlendir(environment, **_kwargs) -> None:
    stats = environment.stats
    satirlar, gecti = [], True
    for ad, esik in P95_ESIK_MS.items():
        girdi = next((g for g in stats.entries.values() if g.name == ad and g.num_requests), None)
        if girdi is None:
            continue
        p95 = girdi.get_response_time_percentile(0.95)
        gecti &= p95 <= esik
        satirlar.append(f"{ad}: istek {girdi.num_requests}, p95 {p95:.0f} ms (eşik {esik} ms)")
    oran = stats.total.fail_ratio
    gecti &= oran < HATA_ORANI_ESIK and bool(satirlar)
    satirlar.append(f"Hata oranı: %{oran * 100:.2f} (eşik %{HATA_ORANI_ESIK * 100:.0f})")
    satirlar.append(f"Sonuç: {'GEÇTİ' if gecti else 'KALDI'}")
    print("\n".join(satirlar))
    environment.process_exit_code = 0 if gecti else 1
