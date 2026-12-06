"""Şema sürümleri, doğrulama sonucunun kaydı ve şema girdisi kontrolü (FR-09, FR-11, FR-13, SRS 3.4).

Kural motoru (rules.py) saf fonksiyonlardan oluşur; bu modül onu veritabanına bağlar:
- Sürüm satırları yalnızca eklenir, güncellenmez. Geri yükleme eski içerikle yeni sürüm oluşturur.
- Her doğrulamada güncel sürümün bulguları silinip yeniden yazılır (SRS 3.5).
- Proje durumu rules.next_status ile SRS 3.4'teki geçişlere göre güncellenir.

Sürüm numarası "en büyük + 1" olarak verilir. Aynı projeye eşzamanlı iki kayıt aynı numarayı almasın diye
çağıran taraf proje satırını SELECT ... FOR UPDATE ile kilitler (routers/deps.py, yazma uç noktaları).
"""
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app import clock
from app.models import CatalogItem, Finding, Project, SchemaVersion
from app.services.estimate import Tahmin, estimate
from app.services.retention import touch
from app.services.rules import (
    AKTIF,
    DUGUM_ADLARI,
    DUGUMLER,
    GECERLI,
    KOD_URETILDI,
    ZORUNLU_DUGUMLER,
    Bilesen,
    Degerlendirme,
    Kunye,
    Olay,
    Sema,
    evaluate,
    next_status,
    validate_params,
)

# Y-18: yeni projenin şeması.
BOS_DUGUMLER: dict[str, Any] = dict.fromkeys(DUGUMLER)
VARSAYILAN_PARAMS = {"chunk_size": 512, "chunk_overlap": 50, "top_k": 5}
PARAMETRELER = tuple(VARSAYILAN_PARAMS)
KAYNAK_MANUEL = "manuel"
KAYNAK_GERI_YUKLEME = "geri yükleme"


@dataclass
class Durum:
    """Bir sürümün güncel doğrulama sonucu: sürüm, şema, değerlendirme ve depolama tahmini."""

    surum: SchemaVersion
    sema: Sema
    degerlendirme: Degerlendirme
    tahmin: Tahmin


# --- Dönüşümler ---

def kunye_of(proje: Project) -> Kunye:
    return Kunye(language=proje.language, formats=frozenset(proje.formats), doc_count=proje.doc_count,
                 avg_pages=proje.avg_pages, privacy=proje.privacy)


def bilesen_of(kayit: CatalogItem) -> Bilesen:
    return Bilesen(id=kayit.id, name=kayit.name, node_type=kayit.node_type, attributes=kayit.attributes,
                   deployment=kayit.deployment, status=kayit.status)


def secilen_kimlik(secim: Any) -> int | None:
    """{"component_id": 3} -> 3, None -> None."""
    return None if secim is None else secim["component_id"]


def katalog_kayitlari(db: Session, nodes: Mapping[str, Any]) -> dict[int, CatalogItem]:
    kimlikler = {k for k in (secilen_kimlik(s) for s in nodes.values()) if k is not None}
    if not kimlikler:
        return {}
    return {k.id: k for k in db.scalars(select(CatalogItem).where(CatalogItem.id.in_(kimlikler)))}


def sema_of(db: Session, nodes: Mapping[str, Any], params: Mapping[str, Any]) -> Sema:
    """Sürümdeki seçimleri katalog kayıtlarıyla kural motorunun şemasına çevirir."""
    kayitlar = katalog_kayitlari(db, nodes)
    secimler: dict[str, Bilesen | None] = {}
    for dugum in DUGUMLER:
        kimlik = secilen_kimlik(nodes.get(dugum))
        kayit = kayitlar.get(kimlik) if kimlik is not None else None
        secimler[dugum] = bilesen_of(kayit) if kayit else None
    return Sema(nodes=secimler, params=dict(params))


# --- Sürümler ---

def current_version(db: Session, proje: Project) -> SchemaVersion:
    return db.scalars(
        select(SchemaVersion).where(SchemaVersion.project_id == proje.id)
        .order_by(SchemaVersion.version_no.desc()).limit(1)
    ).one()


def get_version(db: Session, proje: Project, version_no: int) -> SchemaVersion | None:
    return db.scalar(select(SchemaVersion).where(SchemaVersion.project_id == proje.id,
                                                 SchemaVersion.version_no == version_no))


def list_versions(db: Session, proje: Project) -> list[SchemaVersion]:
    return list(db.scalars(select(SchemaVersion).where(SchemaVersion.project_id == proje.id)
                           .order_by(SchemaVersion.version_no)))


def add_version(db: Session, proje: Project, nodes: Mapping[str, Any], params: Mapping[str, Any],
                kaynak: str) -> SchemaVersion:
    """Yeni sürüm satırı ekler. Çağıran taraf proje satırını kilitlemiş olmalıdır."""
    son = db.scalar(select(func.max(SchemaVersion.version_no)).where(SchemaVersion.project_id == proje.id))
    surum = SchemaVersion(project_id=proje.id, version_no=(son or 0) + 1,
                          nodes={d: nodes.get(d) for d in DUGUMLER},
                          params={p: params[p] for p in PARAMETRELER}, source=kaynak, created_at=clock.now())
    db.add(surum)
    db.flush()
    return surum


# --- Doğrulama ve durum ---

def _bulgulari_yaz(db: Session, surum: SchemaVersion, degerlendirme: Degerlendirme) -> None:
    db.execute(delete(Finding).where(Finding.schema_version_id == surum.id))
    db.add_all(
        Finding(schema_version_id=surum.id, rule_id=b.rule_id, severity=b.severity, node=b.node,
                message=b.message, measured=b.measured, allowed=b.allowed)
        for b in degerlendirme.findings
    )
    db.flush()


def _degerlendir(db: Session, proje: Project, surum: SchemaVersion) -> Durum:
    sema = sema_of(db, surum.nodes, surum.params)
    kunye = kunye_of(proje)
    degerlendirme = evaluate(kunye, sema)
    _bulgulari_yaz(db, surum, degerlendirme)
    return Durum(surum, sema, degerlendirme, estimate(kunye, sema))


def apply_change(db: Session, proje: Project, olay: Olay) -> Durum:
    """Şema kaydı, künye değişikliği veya geri yüklemeden sonra doğrulamayı çalıştırır (FR-11).

    Bulgular güncel sürüme yazılır, durum SRS 3.4'e göre güncellenir, son değişiklik zamanı yenilenir (Y-08).
    """
    durum = _degerlendir(db, proje, current_version(db, proje))
    gecis = next_status(proje.status, olay, durum.degerlendirme.findings, durum.degerlendirme.missing)
    proje.status = gecis.durum
    touch(proje)
    db.flush()
    return durum


def refresh(db: Session, proje: Project) -> Durum:
    """Görüntülemede doğrulamayı yeniden çalıştırır; katalog sonradan değişmiş olabilir (UC-06 3a).

    Şema ve künye değişmediği için KOD_ÜRETİLDİ durumu, yeni bir Kritik doğmadıkça korunur.
    Son değişiklik zamanı güncellenmez (Y-08).
    """
    durum = _degerlendir(db, proje, current_version(db, proje))
    hesaplanan = durum.degerlendirme.status
    if not (proje.status == KOD_URETILDI and hesaplanan == GECERLI):
        proje.status = hesaplanan
    db.flush()
    return durum


# --- Şema girdisi (PUT /schema) ---

def _dugum_hatasi(dugum: str, mesaj: str) -> dict[str, Any]:
    return {"node": dugum, "rule": "FR-09", "message": f"{dugum} ({DUGUM_ADLARI[dugum]}): {mesaj}"}


def _secim_kimligi(secim: Any) -> tuple[int | None, bool]:
    """Gövdedeki seçimi okur: (kimlik, biçim geçerli mi). None boş düğümdür."""
    if secim is None:
        return None, True
    if isinstance(secim, Mapping) and set(secim) == {"component_id"}:
        kimlik = secim["component_id"]
        if isinstance(kimlik, int) and not isinstance(kimlik, bool):
            return kimlik, True
    return None, False


def _dugum_kontrolu(dugum: str, kimlik: int | None, mevcut_kimlik: int | None,
                    kayit: CatalogItem | None) -> str | None:
    """Tek düğümün seçim kuralları (FR-09). Hata mesajı ya da None döndürür."""
    if kimlik is None:
        if mevcut_kimlik is not None and dugum in ZORUNLU_DUGUMLER:
            return "Zorunlu düğümün seçimi değiştirilebilir ancak boşaltılamaz."
        return None
    if kayit is None:
        return f"{kimlik} kimlikli bileşen katalogda yok."
    if kayit.node_type != dugum:
        return f"'{kayit.name}' bir {kayit.node_type} bileşenidir, bu düğüme seçilemez."
    # Pasif bileşen yeni seçimde kullanılamaz; mevcut şemada zaten seçiliyse korunur (FR-18).
    if kayit.status != AKTIF and kimlik != mevcut_kimlik:
        return f"'{kayit.name}' pasif bir bileşendir, yeni seçimlerde kullanılamaz."
    return None


def _secimleri_oku(nodes: Mapping[str, Any]) -> tuple[dict[str, int | None], list[dict]]:
    """Gövdedeki düğümlerin biçimini kontrol eder: (düğüm -> kimlik, biçim hataları)."""
    hatalar = [{"field": f"nodes.{a}", "rule": "FR-09", "message": f"Bilinmeyen düğüm: {a}."}
               for a in nodes if a not in DUGUMLER]
    kimlikler: dict[str, int | None] = {}
    for dugum in DUGUMLER:
        if dugum not in nodes:
            hatalar.append(_dugum_hatasi(dugum, "Düğüm gövdede yok; boş düğüm için null gönderin."))
            continue
        kimlik, bicim_dogru = _secim_kimligi(nodes[dugum])
        if not bicim_dogru:
            hatalar.append(_dugum_hatasi(dugum, 'Seçim null ya da {"component_id": <tam sayı>} olmalıdır.'))
            continue
        kimlikler[dugum] = kimlik
    return kimlikler, hatalar


def _dugumleri_dogrula(db: Session, nodes: Any, mevcut: SchemaVersion) -> tuple[dict[str, Any], list[dict]]:
    if not isinstance(nodes, Mapping):
        return {}, [{"field": "nodes", "rule": "FR-09",
                     "message": "nodes, N1-N7 anahtarlarını içeren bir nesne olmalıdır."}]
    kimlikler, hatalar = _secimleri_oku(nodes)
    temiz = {d: None if k is None else {"component_id": k} for d, k in kimlikler.items()}
    kayitlar = katalog_kayitlari(db, temiz)
    for dugum, kimlik in kimlikler.items():
        kayit = kayitlar.get(kimlik) if kimlik is not None else None
        mesaj = _dugum_kontrolu(dugum, kimlik, secilen_kimlik(mevcut.nodes.get(dugum)), kayit)
        if mesaj:
            hatalar.append(_dugum_hatasi(dugum, mesaj))
    return temiz, hatalar


def validate_schema_input(db: Session, govde: Mapping[str, Any],
                          mevcut: SchemaVersion) -> tuple[dict[str, Any], dict[str, Any], list[dict]]:
    """PUT /schema gövdesini doğrular: (nodes, params, hatalar). Hata varsa kayıt yapılmaz (422)."""
    nodes, hatalar = _dugumleri_dogrula(db, govde.get("nodes"), mevcut)
    params = govde.get("params")
    if not isinstance(params, Mapping):
        hatalar.append({"field": "params", "rule": "FR-10",
                        "message": "params, chunk_size, chunk_overlap ve top_k alanlarını içeren bir nesne olmalıdır."})
        return nodes, {}, hatalar
    hatalar += validate_params(params)
    return nodes, {p: params.get(p) for p in PARAMETRELER}, hatalar


def is_same_as(surum: SchemaVersion, nodes: Mapping[str, Any], params: Mapping[str, Any]) -> bool:
    """Gönderilen şema güncel sürümle aynıysa True (Y-26: aynı içerikli kayıt yeni sürüm oluşturmaz)."""
    return dict(surum.nodes) == {d: nodes.get(d) for d in DUGUMLER} and dict(surum.params) == dict(params)
