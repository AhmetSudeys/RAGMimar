"""Kod Üretici birim testleri (FR-14, NFR-05). Şemalar katalog.json ve presets.json'dan bileşen adıyla kurulur."""
import hashlib
import re

import pytest
import yaml

from app.codegen.generator import CEKIRDEK_DOSYASI, DOSYALAR, generate
from app.seed.yukle import KATALOG_DOSYASI, SABLON_DOSYASI, json_oku

pytestmark = pytest.mark.unit

KATALOG = {(b["name"], b["node_type"]): b for b in json_oku(KATALOG_DOSYASI)["bilesenler"]}
SABLONLAR = {s["name"]: s for s in json_oku(SABLON_DOSYASI)["sablonlar"]}
YEREL = "Türkçe – Tamamen Yerel"
BULUT = "İngilizce – Bulut API"
MINIMUM = "Minimum – Hızlı Başlangıç"


def sema(ad: str, **degisiklik):
    """Hazır şablondan (bilesenler, params) çifti kurar; degisiklik düğüm -> bileşen adı (None boşaltır)."""
    sablon = SABLONLAR[ad]
    adlar = {**sablon["nodes"], **{k: v for k, v in degisiklik.items() if k.startswith("N")}}
    bilesenler = {d: (KATALOG[(a, d)] if a else None) for d, a in adlar.items()}
    return bilesenler, dict(sablon["params"])


def uret(ad: str, **degisiklik) -> dict[str, str]:
    bilesenler, params = sema(ad, **degisiklik)
    return generate("Örnek Proje", 3, bilesenler, params)


def mermaid_bloklari(readme: str) -> list[str]:
    return re.findall(r"```mermaid\n(.*?)```", readme, flags=re.S)


@pytest.mark.tc("TC-UT-65")
def test_sekiz_dosya():
    cikti = uret(MINIMUM)
    assert tuple(cikti) == DOSYALAR
    assert len(cikti) == 8
    assert all(isinstance(icerik, str) and icerik for icerik in cikti.values())


@pytest.mark.tc("TC-UT-66")
def test_requirements_sirali_tekrarsiz():
    # BGE Reranker ve multilingual-e5 aynı sentence-transformers paketini paylaşır.
    satirlar = uret(YEREL)["requirements.txt"].splitlines()
    assert all(re.fullmatch(r"[A-Za-z0-9_.\-]+==[0-9][^=\s]*", s) for s in satirlar)
    adlar = [s.split("==")[0].lower() for s in satirlar]
    assert len(adlar) == len(set(adlar))
    assert adlar == sorted(adlar)
    assert set(CEKIRDEK_DOSYASI.read_text(encoding="utf-8").split()) <= set(satirlar)
    assert satirlar.count("sentence-transformers==6.3.0") == 1


@pytest.mark.tc("TC-UT-67")
def test_env_example_bos_degerler():
    # N3 Cohere ve N7 OpenAI: COHERE_API_KEY ve OPENAI_API_KEY; çakışma için N6 Cohere eklenir.
    satirlar = uret(BULUT, N6="Cohere Rerank Multilingual v3")[".env.example"].splitlines()
    # İsteğe bağlı OpenRouter anahtarı açıklama satırıyla birlikte en sona eklenir.
    degerler = [s for s in satirlar if not s.startswith("#")]
    assert degerler == ["COHERE_API_KEY=", "OPENAI_API_KEY=", "OPENROUTER_API_KEY="]
    assert uret(YEREL)[".env.example"].count("=") == 1  # yalnızca OLLAMA_BASE_URL=


@pytest.mark.tc("TC-UT-68")
@pytest.mark.parametrize("n6_dolu", [True, False])
def test_mermaid_tek_blok_n6_bos(n6_dolu):
    ad = "BGE Reranker v2 M3" if n6_dolu else None
    readme = uret(YEREL, N6=ad)["README.md"]
    bloklar = mermaid_bloklari(readme)
    assert len(bloklar) == 1 and readme.count("```mermaid") == 1
    assert "N1 --> N2 --> N3 --> N4" in bloklar[0]
    for bilesen in SABLONLAR[YEREL]["nodes"].values():
        if bilesen != ad and bilesen != "BGE Reranker v2 M3":
            assert bilesen.replace('"', "'") in bloklar[0]
    if n6_dolu:
        assert "Soru --> N3 --> N4 --> N5 --> N6 --> N7" in bloklar[0]
        assert "BGE Reranker v2 M3" in bloklar[0]
    else:
        assert "Soru --> N3 --> N4 --> N5 --> N7" in bloklar[0]
        assert "N6" not in bloklar[0]


@pytest.mark.tc("TC-UT-68")
def test_proje_adindaki_satir_sonu_readme_yapisini_bozmaz():
    # BUG-06: guvenlik_yukleri.json XSS-09; addaki satır sonu ikinci bir mermaid bloğu açmamalı.
    ad = '```mermaid' + chr(10) + 'graph TD' + chr(10) + 'A["<img src=x onerror=alert(1)>"]' + chr(10) + '```'
    bilesenler, params = sema(YEREL)
    readme = generate(ad, 1, bilesenler, params)["README.md"]
    satirlar = readme.splitlines()
    assert satirlar[0] == '# ```mermaid graph TD A["<img src=x onerror=alert(1)>"] ```'
    assert [s for s in satirlar if s.startswith("```mermaid")] == ["```mermaid"]
    assert len(mermaid_bloklari(readme)) == 1


@pytest.mark.tc("TC-UT-69")
def test_config_yaml_sema_ile_ayni():
    bilesenler, _ = sema(YEREL, N6=None)
    params = {"chunk_size": 700, "chunk_overlap": 100, "top_k": 8}
    cfg = yaml.safe_load(generate("Örnek", 1, bilesenler, params)["config.yaml"])
    assert list(cfg["nodes"]) == ["N1", "N2", "N3", "N4", "N5", "N6", "N7"]
    assert cfg["nodes"]["N6"] is None
    for dugum, kayit in bilesenler.items():
        if kayit is None:
            continue
        assert cfg["nodes"][dugum] == {"name": kayit["name"], "class": kayit["langchain_class"],
                                       "model": kayit["attributes"].get("model"),
                                       "deployment": kayit["deployment"]}
    assert (cfg["chunk_size"], cfg["chunk_overlap"], cfg["top_k"]) == (700, 100, 8)


@pytest.mark.tc("TC-UT-68")
def test_readme_karma_yukleyici_gercek_siniflari_gosterir():
    # N-30: Karma Yükleyici katalogda DirectoryLoader olarak kayıtlı ama kod uzantıya göre yükleyici seçer;
    # README tablosu kodda kullanılan sınıfları göstermeli.
    satir = next(s for s in uret(YEREL)["README.md"].splitlines() if s.startswith("| N1 |"))
    assert satir == ("| N1 | Karma Yükleyici | uzantıya göre: BSHTMLLoader, Docx2txtLoader, PyPDFLoader, TextLoader "
                     "| yerel |")
    tek = next(s for s in uret(BULUT)["README.md"].splitlines() if s.startswith("| N1 |"))
    assert "langchain_community.document_loaders.PyPDFLoader" in tek


@pytest.mark.tc("TC-UT-68")
def test_readme_yerel_model_kurulumunu_anlatir():
    # Kullanılabilirlik oturumu K3: Ollama seçiliyken README modelin nasıl kurulacağını anlatmalı.
    readme = uret(YEREL)["README.md"]
    assert "## Yerel modeller" in readme
    assert "ollama pull qwen2.5:7b-instruct" in readme
    assert "host.docker.internal" in readme
    assert "multilingual-e5-large" in readme.split("## Yerel modeller")[1]
    assert "## Yerel modeller" not in uret(MINIMUM)["README.md"]


@pytest.mark.tc("TC-UT-68")
def test_readme_kurulumu_adim_adim_anlatir():
    # Kurulum Docker ile 7 numaralı adımda anlatılır; şemanın istediği anahtarlar 3. adımda listelenir.
    readme = uret(MINIMUM)["README.md"]
    for no in range(1, 8):
        assert f"**{no}. " in readme
    adim3 = readme.split("**3. ")[1].split("**4. ")[0]
    assert "- `OPENAI_API_KEY`" in adim3
    assert '"${PWD}/data:/app/data"' in readme and '"$(pwd)/data:/app/data"' in readme
    assert "OLLAMA_BASE_URL=http://host.docker.internal:11434" in uret(YEREL)["README.md"].split("**4. ")[0]


@pytest.mark.tc("TC-UT-99")
def test_torch_cpu_kaynagindan_kurulur():
    # BUG-05: sentence-transformers torch'u çeker; CUDA paketleri yerine CPU tekerlekleri kurulmalı.
    cpu = "--extra-index-url https://download.pytorch.org/whl/cpu"
    yerel = uret(YEREL)
    assert f"pip install --no-cache-dir {cpu} -r requirements.txt" in yerel["Dockerfile"]
    assert f"pip install {cpu} -r requirements.txt" in yerel["README.md"]
    bulut = uret(BULUT)
    assert cpu not in bulut["Dockerfile"] and cpu not in bulut["README.md"]


@pytest.mark.tc("TC-UT-72")
def test_belirlenimcilik_20_uretim():
    bilesenler, params = sema(YEREL)
    ozetler: dict[str, set[str]] = {yol: set() for yol in DOSYALAR}
    for _ in range(20):
        for yol, icerik in generate("Örnek", 1, bilesenler, params).items():
            ozetler[yol].add(hashlib.sha256(icerik.encode("utf-8")).hexdigest())
    assert all(len(o) == 1 for o in ozetler.values())


@pytest.mark.parametrize("ad", [YEREL, BULUT, MINIMUM])
def test_hazir_sablonlarin_python_dosyalari_derlenir(ad):
    cikti = uret(ad)
    for yol in ("rag/components.py", "rag/ingest.py", "rag/query.py"):
        compile(cikti[yol], yol, "exec")
    assert "os.environ" in cikti["rag/components.py"]
    assert "cl100k_base" in cikti["rag/components.py"]


def test_yerel_sablon_hibrit_ve_reranker_kodu():
    kod = uret(YEREL)["rag/components.py"]
    assert "weights=[0.5, 0.5]" in kod and "CrossEncoderReranker" in kod
    assert "num_ctx=32768" in kod and "CohereRerank" not in kod


def test_bos_zorunlu_dugum_hata_verir():
    bilesenler, params = sema(MINIMUM, N4=None)
    with pytest.raises(ValueError, match="N4"):
        generate("x", 1, bilesenler, params)


@pytest.mark.tc("TC-UT-67")
def test_openrouter_secenegi():
    # Claude'un OpenRouter karşılığı var: kendi anahtarı yoksa OPENROUTER_API_KEY ile OpenRouter'a bağlanır.
    cikti = uret(MINIMUM, N7="Claude Sonnet")
    kod = cikti["rag/components.py"]
    compile(kod, "components.py", "exec")
    assert 'ChatOpenAI(model="anthropic/claude-sonnet-4.5", api_key=os.environ["OPENROUTER_API_KEY"]' in kod
    assert 'return ChatAnthropic(model=model, api_key=os.environ["ANTHROPIC_API_KEY"])' in kod
    assert "OPENROUTER_API_KEY=" in cikti[".env.example"] and "OPENROUTER_API_KEY" in cikti["README.md"]
    assert "langchain-openai==1.8.7" in cikti["requirements.txt"].splitlines()

    # Cohere reranker OpenRouter'ın /rerank uç noktasına bağlanabilir.
    kod = uret(MINIMUM, N6="Cohere Rerank Multilingual v3")["rag/components.py"]
    compile(kod, "components.py", "exec")
    assert "class OpenRouterRerank(BaseDocumentCompressor)" in kod
    assert 'OpenRouterRerank(model="cohere/rerank-v3.5"' in kod and 'not os.environ.get("COHERE_API_KEY")' in kod

    # Yalnızca OpenRouter'la çalışan bileşen: tek anahtar, seçenek satırı tekrar edilmez.
    cikti = uret(MINIMUM, N3="BGE-M3 (OpenRouter)", N7="Llama 3.1 8B (OpenRouter)")
    kod = cikti["rag/components.py"]
    compile(kod, "components.py", "exec")
    assert "OPENAI_API_KEY" not in kod and "check_embedding_ctx_length=False" in kod
    assert cikti[".env.example"].splitlines() == ["OPENROUTER_API_KEY="]

    # Yerel şemada OpenRouter izi yok.
    assert "OPENROUTER" not in "".join(uret(YEREL).values())
