"""Uyumluluk doğrulayıcı (M4): iş kuralları, bulgular ve proje durumu.

SRS 3.3 (BR-01-BR-06, BR-08, BR-12), FR-11, FR-18 ve SRS 3.4 durum modeli. Uygulama ayrıntıları
GELISTIRME.md bölüm 6.5 ve bölüm 9'daki yorum kararlarındadır.

Bu modül saf fonksiyonlardan oluşur: veritabanına dokunmaz. Girdi olarak künye, şema ve seçili
bileşen kayıtlarını alır; bulgu listesi ve durum döndürür. API katmanı kayıtları veritabanından okuyup
buradaki veri sınıflarına çevirir.

Hesaplarda ondalık sayı karşılaştırması yapılmaz; 0,80 ve 0,75 gibi oranlar tam sayı çarpımıyla
karşılaştırılır.
"""
from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field, replace
from enum import StrEnum
from typing import Any

from app.services.estimate import (
    YEREL_UYARI_SINIRI_BAYT,
    format_gb,
    format_int,
    index_size_bytes,
    vector_count,
)

# --- Sabitler (SRS'teki yazımla aynı; app.models içindeki kümelerle eşleşir) ---

TASLAK = "TASLAK"
GECERSIZ = "GEÇERSİZ"
GECERLI = "GEÇERLİ"
KOD_URETILDI = "KOD_ÜRETİLDİ"

KRITIK = "Kritik"
UYARI = "Uyarı"
BILGI = "Bilgi"
_SEVIYE_SIRASI = {KRITIK: 0, UYARI: 1, BILGI: 2}

DUGUMLER = ("N1", "N2", "N3", "N4", "N5", "N6", "N7")
ZORUNLU_DUGUMLER = ("N1", "N2", "N3", "N4", "N5", "N7")
DUGUM_ADLARI = {
    "N1": "Doküman Yükleyici",
    "N2": "Parçalayıcı",
    "N3": "Embedding Modeli",
    "N4": "Vektör Deposu",
    "N5": "Retriever",
    "N6": "Reranker",
    "N7": "Üretici LLM",
}
FORMATLAR = ("pdf", "txt", "md", "html", "docx")
DIL_KONTROLLU_DUGUMLER = ("N3", "N6", "N7")  # BR-01

# BR-04 ve BR-06 parametre aralıkları (sınırlar dahil).
CHUNK_SIZE_MIN, CHUNK_SIZE_MAX = 100, 2048
TOP_K_MIN, TOP_K_MAX = 1, 50

AKTIF = "aktif"
PASIF = "pasif"
API = "api"
YEREL = "yerel"


# --- Veri sınıfları ---

@dataclass(frozen=True)
class Kunye:
    """Proje künyesi (FR-05). language: tr, en veya multi (Y-04). privacy: düşük, orta veya yüksek."""

    language: str
    formats: frozenset[str]
    doc_count: int
    avg_pages: int
    privacy: str


@dataclass(frozen=True)
class Bilesen:
    """Katalog bileşeni. attributes düğüm türüne göre değişir (GELISTIRME.md bölüm 6.2)."""

    id: int
    name: str
    node_type: str
    attributes: Mapping[str, Any]
    deployment: str = YEREL
    status: str = AKTIF


@dataclass(frozen=True)
class Sema:
    """Şema: düğüm başına seçili bileşen (boşsa None) ve parametreler."""

    nodes: Mapping[str, Bilesen | None]
    params: Mapping[str, Any]

    def bilesen(self, dugum: str) -> Bilesen | None:
        return self.nodes.get(dugum)

    def with_node(self, dugum: str, bilesen: Bilesen | None) -> Sema:
        """Tek düğümü değiştirilmiş yeni bir şema döndürür; asıl şema değişmez."""
        return replace(self, nodes={**self.nodes, dugum: bilesen})


@dataclass(frozen=True)
class Bulgu:
    """FR-11 bulgusu: kural ID, seviye, düğüm, açıklama, ölçülen ve izin verilen değer."""

    rule_id: str
    severity: str
    node: str
    message: str
    measured: str
    allowed: str


@dataclass(frozen=True)
class Degerlendirme:
    """evaluate sonucu. missing: boş zorunlu düğümler, şema sırasıyla."""

    findings: list[Bulgu]
    status: str
    missing: list[str] = field(default_factory=list)

    @property
    def kritik_sayisi(self) -> int:
        return sum(1 for b in self.findings if b.severity == KRITIK)


# --- Yardımcılar ---

def _sayi(deger: int) -> str:
    return format_int(deger)


def _liste(degerler: Iterable[str]) -> str:
    return ", ".join(degerler)


def _formatlari_sirala(formatlar: Iterable[str]) -> list[str]:
    """Formatları SRS'teki sabit sırayla döndürür; bilinmeyenler sona alfabetik eklenir."""
    kume = set(formatlar)
    bilinen = [f for f in FORMATLAR if f in kume]
    return bilinen + sorted(kume - set(FORMATLAR))


# --- Kurallar. Her kural bulgu listesi döndürür; ihtiyaç duyduğu düğüm boşsa boş liste. ---

def _br01_dil(kunye: Kunye, sema: Sema) -> list[Bulgu]:
    """BR-01: N3, N6 ve N7'nin dil listesi içerik dilini (multi için 'multi' değerini) içermeli."""
    bulgular = []
    for dugum in DIL_KONTROLLU_DUGUMLER:
        bilesen = sema.bilesen(dugum)
        if bilesen is None:
            continue
        diller = list(bilesen.attributes["languages"])
        if kunye.language in diller:
            continue
        olculen = _liste(diller)
        bulgular.append(Bulgu(
            "BR-01", KRITIK, dugum,
            f"{DUGUM_ADLARI[dugum]} '{bilesen.name}' projenin içerik dilini desteklemiyor. "
            f"Bileşenin dilleri: {olculen}. Gerekli dil: {kunye.language}.",
            olculen, kunye.language,
        ))
    return bulgular


def _br02_olcek(kunye: Kunye, sema: Sema) -> list[Bulgu]:
    """BR-02: V <= 0,80 x max_vektör bulgu yok; V <= max_vektör Uyarı; V > max_vektör Kritik."""
    depo = sema.bilesen("N4")
    if depo is None:
        return []
    v = vector_count(kunye.doc_count, kunye.avg_pages, sema.params["chunk_size"])
    max_vektor = depo.attributes["max_vectors"]
    if 5 * v <= 4 * max_vektor:
        return []
    if v <= max_vektor:
        esik = _sayi(max_vektor * 4 // 5)
        return [Bulgu(
            "BR-02", UYARI, "N4",
            f"Tahmini vektör sayısı {_sayi(v)}, '{depo.name}' kapasitesinin %80'i olan {esik} değerini aşıyor. "
            f"Kapasite: {_sayi(max_vektor)} vektör.",
            _sayi(v), esik,
        )]
    return [Bulgu(
        "BR-02", KRITIK, "N4",
        f"Tahmini vektör sayısı {_sayi(v)}, '{depo.name}' için en fazla {_sayi(max_vektor)} vektör sınırını aşıyor.",
        _sayi(v), _sayi(max_vektor),
    )]


def _br03_gizlilik(kunye: Kunye, sema: Sema) -> list[Bulgu]:
    """BR-03: api dağıtımlı her bileşen; gizlilik yüksekse Kritik, ortaysa Uyarı, düşükse bulgu yok."""
    seviye = {"yüksek": KRITIK, "orta": UYARI}.get(kunye.privacy)
    if seviye is None:
        return []
    bulgular = []
    for dugum in DUGUMLER:
        bilesen = sema.bilesen(dugum)
        if bilesen is None or bilesen.deployment != API:
            continue
        bulgular.append(Bulgu(
            "BR-03", seviye, dugum,
            f"Gizlilik seviyesi {kunye.privacy} olan projede {DUGUM_ADLARI[dugum]} '{bilesen.name}' "
            f"dağıtım türü {API}. Bu gizlilik seviyesinde önerilen dağıtım türü: {YEREL}.",
            API, YEREL,
        ))
    return bulgular


def _br04_max_token(kunye: Kunye, sema: Sema) -> list[Bulgu]:
    """BR-04: chunk_size, embedding modelinin max_token değerini aşarsa N2 için Kritik."""
    embedding = sema.bilesen("N3")
    if sema.bilesen("N2") is None or embedding is None:
        return []
    chunk_size = sema.params["chunk_size"]
    max_token = embedding.attributes["max_token"]
    if chunk_size <= max_token:
        return []
    return [Bulgu(
        "BR-04", KRITIK, "N2",
        f"chunk_size {_sayi(chunk_size)}, embedding modeli '{embedding.name}' için en fazla "
        f"{_sayi(max_token)} token olan max_token değerini aşıyor.",
        _sayi(chunk_size), _sayi(max_token),
    )]


def _br05_boyut(kunye: Kunye, sema: Sema) -> list[Bulgu]:
    """BR-05: embedding vektör boyutu, vektör deposunun max_boyut değerinden büyükse N4 için Kritik."""
    embedding, depo = sema.bilesen("N3"), sema.bilesen("N4")
    if embedding is None or depo is None:
        return []
    boyut = embedding.attributes["dimension"]
    max_boyut = depo.attributes["max_dimension"]
    if boyut <= max_boyut:
        return []
    return [Bulgu(
        "BR-05", KRITIK, "N4",
        f"Embedding vektör boyutu {_sayi(boyut)}, '{depo.name}' için en fazla {_sayi(max_boyut)} olan "
        f"boyut sınırını aşıyor.",
        _sayi(boyut), _sayi(max_boyut),
    )]


def _br06_baglam(kunye: Kunye, sema: Sema) -> list[Bulgu]:
    """BR-06: top_k x chunk_size > 0,75 x bağlam penceresi ise N5 için Uyarı."""
    llm = sema.bilesen("N7")
    if sema.bilesen("N5") is None or llm is None:
        return []
    toplam = sema.params["top_k"] * sema.params["chunk_size"]
    pencere = llm.attributes["context_window"]
    if 4 * toplam <= 3 * pencere:
        return []
    esik = _sayi(pencere * 3 // 4)
    return [Bulgu(
        "BR-06", UYARI, "N5",
        f"Getirilen metin top_k x chunk_size = {_sayi(toplam)} token, '{llm.name}' bağlam penceresinin "
        f"%75'i olan {esik} token değerini aşıyor.",
        _sayi(toplam), esik,
    )]


def _br08_format(kunye: Kunye, sema: Sema) -> list[Bulgu]:
    """BR-08: künyedeki formatlardan yükleyicinin desteklemedikleri varsa N1 için tek Kritik."""
    yukleyici = sema.bilesen("N1")
    if yukleyici is None:
        return []
    desteklenen = set(yukleyici.attributes["formats"])
    eksik = _formatlari_sirala(set(kunye.formats) - desteklenen)
    if not eksik:
        return []
    olculen = _liste(eksik)
    izin = _liste(_formatlari_sirala(desteklenen))
    return [Bulgu(
        "BR-08", KRITIK, "N1",
        f"Yükleyici '{yukleyici.name}' künyedeki şu formatları desteklemiyor: {olculen}. "
        f"Desteklenen formatlar: {izin}.",
        olculen, izin,
    )]


def _br12_depolama(kunye: Kunye, sema: Sema) -> list[Bulgu]:
    """BR-12: her zaman Bilgi (Y-10); N4 yerel ve S > 16 GB ise ayrıca Uyarı."""
    embedding, depo = sema.bilesen("N3"), sema.bilesen("N4")
    if embedding is None or depo is None:
        return []
    v = vector_count(kunye.doc_count, kunye.avg_pages, sema.params["chunk_size"])
    boyut = embedding.attributes["dimension"]
    bayt = index_size_bytes(v, boyut)
    gb = format_gb(bayt)
    yerel = depo.deployment == YEREL
    sinir_metni = format_gb(YEREL_UYARI_SINIRI_BAYT)
    bilgi_izin = sinir_metni if yerel else "sınır uygulanmaz"
    bilgi_ek = f"Yerel vektör deposu için uyarı sınırı {sinir_metni}." if yerel else (
        "api dağıtımlı vektör deposunda sınır uygulanmaz.")
    bulgular = [Bulgu(
        "BR-12", BILGI, "N4",
        f"Tahmini indeks boyutu: {gb} (V = {_sayi(v)}, vektör boyutu {_sayi(boyut)}). {bilgi_ek}",
        gb, bilgi_izin,
    )]
    if yerel and bayt > YEREL_UYARI_SINIRI_BAYT:
        olculen = f"{_sayi(bayt)} bayt"
        izin = f"{_sayi(YEREL_UYARI_SINIRI_BAYT)} bayt"
        bulgular.append(Bulgu(
            "BR-12", UYARI, "N4",
            f"Tahmini indeks boyutu {olculen} ({gb}), yerel vektör deposu için {izin} ({sinir_metni}) sınırını aşıyor.",
            olculen, izin,
        ))
    return bulgular


def _fr18_pasif(kunye: Kunye, sema: Sema) -> list[Bulgu]:
    """FR-18 ve Y-09: pasif bileşen içeren her düğüm için Bilgi bulgusu."""
    bulgular = []
    for dugum in DUGUMLER:
        bilesen = sema.bilesen(dugum)
        if bilesen is None or bilesen.status != PASIF:
            continue
        bulgular.append(Bulgu(
            "FR-18", BILGI, dugum,
            f"{DUGUM_ADLARI[dugum]} '{bilesen.name}' katalogda {PASIF}. Şemada korunur ancak yeni seçimlerde "
            f"yalnızca {AKTIF} bileşenler listelenir.",
            PASIF, AKTIF,
        ))
    return bulgular


KURALLAR: tuple[Callable[[Kunye, Sema], list[Bulgu]], ...] = (
    _br01_dil,
    _br02_olcek,
    _br03_gizlilik,
    _br04_max_token,
    _br05_boyut,
    _br06_baglam,
    _br08_format,
    _br12_depolama,
    _fr18_pasif,
)


# --- Parametre doğrulama (BR-04, BR-06; API 422'ye çevirir) ---

def _tam_sayi_mi(deger: Any) -> bool:
    """bool, Python'da int'in alt sınıfıdır; true/false tam sayı kabul edilmez."""
    return isinstance(deger, int) and not isinstance(deger, bool)


def _aralik_hatasi(alan: str, kural: str, alt: int, ust: int) -> dict[str, Any]:
    return {
        "field": alan,
        "rule": kural,
        "message": f"{alan} {alt} ile {ust} arasında bir tam sayı olmalıdır.",
        "allowed": f"{alt}-{ust}",
    }


def _aralik_disi(deger: Any, alt: int, ust: int) -> bool:
    return not _tam_sayi_mi(deger) or not alt <= deger <= ust


def validate_params(params: Mapping[str, Any]) -> list[dict[str, Any]]:
    """chunk_size, chunk_overlap ve top_k aralıklarını kontrol eder; alan bazlı hata listesi döndürür.

    Boş liste parametrelerin geçerli olduğunu gösterir. chunk_size geçersizse chunk_overlap için üst
    sınır bilinemediğinden yalnızca 0 veya daha büyük tam sayı olması kontrol edilir.
    """
    hatalar = []
    chunk_size = params.get("chunk_size")
    chunk_size_gecerli = not _aralik_disi(chunk_size, CHUNK_SIZE_MIN, CHUNK_SIZE_MAX)
    if not chunk_size_gecerli:
        hatalar.append(_aralik_hatasi("chunk_size", "BR-04", CHUNK_SIZE_MIN, CHUNK_SIZE_MAX))

    overlap = params.get("chunk_overlap")
    if chunk_size_gecerli:
        if _aralik_disi(overlap, 0, chunk_size // 2):
            hatalar.append(_aralik_hatasi("chunk_overlap", "BR-04", 0, chunk_size // 2))
    elif not _tam_sayi_mi(overlap) or overlap < 0:
        hatalar.append({
            "field": "chunk_overlap",
            "rule": "BR-04",
            "message": "chunk_overlap 0 ile chunk_size değerinin yarısı arasında bir tam sayı olmalıdır.",
            "allowed": "0-chunk_size//2",
        })

    if _aralik_disi(params.get("top_k"), TOP_K_MIN, TOP_K_MAX):
        hatalar.append(_aralik_hatasi("top_k", "BR-06", TOP_K_MIN, TOP_K_MAX))
    return hatalar


# --- Değerlendirme ve durum ---

def missing_nodes(sema: Sema) -> list[str]:
    """Boş zorunlu düğümler (N1-N5, N7). N6 opsiyoneldir."""
    return [d for d in ZORUNLU_DUGUMLER if sema.bilesen(d) is None]


def compute_status(eksik_dugum_var: bool, bulgular: Iterable[Bulgu]) -> str:
    """FR-11: eksik zorunlu düğüm varsa TASLAK; değilse Kritik varsa GEÇERSİZ; değilse GEÇERLİ."""
    if eksik_dugum_var:
        return TASLAK
    if any(b.severity == KRITIK for b in bulgular):
        return GECERSIZ
    return GECERLI


def _siralama_anahtari(bulgu: Bulgu) -> tuple[int, int, str]:
    return DUGUMLER.index(bulgu.node), _SEVIYE_SIRASI[bulgu.severity], bulgu.rule_id


def evaluate(kunye: Kunye, sema: Sema) -> Degerlendirme:
    """Bütün kuralları çalıştırır, bulguları düğüm ve seviye sırasıyla ve durumu döndürür.

    Parametrelerin validate_params ile önceden doğrulanmış olması beklenir; geçersizse ValueError.
    Döndürülen durum KOD_ÜRETİLDİ olmaz; o durumu next_status yönetir.
    """
    hatalar = validate_params(sema.params)
    if hatalar:
        raise ValueError(f"Geçersiz parametreler: {[h['field'] for h in hatalar]}")
    bulgular = [bulgu for kural in KURALLAR for bulgu in kural(kunye, sema)]
    bulgular.sort(key=_siralama_anahtari)
    eksik = missing_nodes(sema)
    return Degerlendirme(bulgular, compute_status(bool(eksik), bulgular), eksik)


# --- Durum geçişleri (SRS 3.4) ---

class Olay(StrEnum):
    SEMA_KAYDI = "şema kaydı"  # Bileşen veya parametre kaydı, şablon uygulama
    KUNYE_DEGISIKLIGI = "künye değişikliği"
    GERI_YUKLEME = "geri yükleme"  # FR-13: geri yükleme yeni bir şema sürümü oluşturur
    KOD_URET = "kod üret"


@dataclass(frozen=True)
class Gecis:
    """next_status sonucu.

    izinli False ise olay reddedilmiştir (API'de 409 GENERATION_BLOCKED), durum değişmez ve engeller
    listesi eksik düğümleri ve Kritik bulguları taşır. gecis_id SRS 3.4'teki T1-T9'dan biridir; durumun
    kendisine döndüğü ve tabloda adı olmayan geçişlerde None olur.
    """

    durum: str
    izinli: bool = True
    gecis_id: str | None = None
    engeller: list[dict[str, Any]] = field(default_factory=list)


_DEGISIKLIK_GECISLERI = {
    (TASLAK, GECERLI): "T1",
    (TASLAK, GECERSIZ): "T2",
    (GECERLI, GECERSIZ): "T3",
    (GECERSIZ, GECERLI): "T4",
    (KOD_URETILDI, GECERLI): "T7",
    (KOD_URETILDI, GECERSIZ): "T8",
}


def generation_blockers(eksik: Iterable[str], bulgular: Iterable[Bulgu]) -> list[dict[str, Any]]:
    """BR-07: kod üretimini engelleyen eksik zorunlu düğümler ve Kritik bulgular, 409 ayrıntısı olarak."""
    engeller: list[dict[str, Any]] = [
        {"node": d, "rule": "BR-07", "message": f"Zorunlu düğüm {d} ({DUGUM_ADLARI[d]}) boş."}
        for d in eksik
    ]
    engeller += [
        {"node": b.node, "rule": b.rule_id, "message": b.message}
        for b in bulgular if b.severity == KRITIK
    ]
    return engeller


def _kod_uret(onceki: str, eksik: list[str], bulgular: list[Bulgu]) -> Gecis:
    """T5, T6 ve izin verilmeyen geçişler. BR-07: eksik yok ve Kritik yok iken üretim yapılır."""
    engeller = generation_blockers(eksik, bulgular)
    if onceki in (GECERLI, KOD_URETILDI) and not engeller:
        return Gecis(KOD_URETILDI, True, "T5" if onceki == GECERLI else "T6")
    return Gecis(onceki, False, None, engeller)


def next_status(onceki: str, olay: Olay, bulgular: Iterable[Bulgu], eksik: Iterable[str]) -> Gecis:
    """Önceki durum ve olaydan yeni durumu hesaplar (SRS 3.4).

    bulgular ve eksik, olaydan sonraki güncel şemanın evaluate sonucudur.
    - KOD_URET: GEÇERLİ ise T5, KOD_ÜRETİLDİ ise T6. TASLAK ve GEÇERSİZ'de reddedilir, durum değişmez.
    - Şema, künye veya geri yükleme: durum FR-11 kuralıyla yeniden hesaplanır (T1-T4, T7, T8).
      Eksik düğümlü sürümün geri yüklenmesi TASLAK verir (T9). TASLAK'ta eksik düğüm sürerken durum
      TASLAK kalır.
    """
    bulgu_listesi = list(bulgular)
    eksik_liste = list(eksik)
    if olay is Olay.KOD_URET:
        return _kod_uret(onceki, eksik_liste, bulgu_listesi)
    hedef = compute_status(bool(eksik_liste), bulgu_listesi)
    if olay is Olay.GERI_YUKLEME and hedef == TASLAK and onceki != TASLAK:
        return Gecis(hedef, True, "T9")
    return Gecis(hedef, True, _DEGISIKLIK_GECISLERI.get((onceki, hedef)))
