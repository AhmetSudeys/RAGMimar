"""Deneme Alanı uç noktaları (CR-01: FR-24-FR-28, BR-14, BR-15, NFR-13; GELISTIRME.md 15.3).

Sözleşme:
- GET    /api/p/{belirtec}/deneme/uygunluk            uygunluk, nedenler, bilgiler, gerekli anahtar adları ve
                                                      OpenRouter seçeneğinde istenecek anahtar adları
- POST   /api/p/{belirtec}/deneme                     multipart: "dosyalar" (1-5 dosya) ve "anahtarlar" (JSON nesnesi,
                                                      ad -> değer); 202 ve oturum kimliği
- GET    /api/p/{belirtec}/deneme/{oturum}            durum, adım, hata
- POST   /api/p/{belirtec}/deneme/{oturum}/soru       {"soru": "..."}; cevap ve kaynaklar
- DELETE /api/p/{belirtec}/deneme/{oturum}            oturumu kapatır, her şeyi siler; 204

NFR-13: Anahtarlar yanıtta, logda, veritabanında ve diskte yer almaz. İstek gövdeleri loglanmaz; sağlayıcı
hatalarının metni hiçbir yere aktarılmaz.
"""
import json
from typing import Annotated, Any

from fastapi import APIRouter, Body, File, Form, Response, UploadFile, status
from sqlalchemy.orm import Session

from app.errors import (
    NOT_FOUND,
    TRIAL_FULL,
    TRIAL_NOT_ALLOWED,
    TRIAL_NOT_READY,
    TRIAL_PROVIDER_ERROR,
    VALIDATION_ERROR,
    ApiError,
)
from app.models import Project
from app.routers.deps import DbOturumu, OkunanProje
from app.services import openrouter, versions
from app.services.deneme import hat, oturumlar, saglayicilar, uygunluk
from app.services.deneme.oturumlar import Oturum, yonetici
from app.services.deneme.saglayicilar import DenemeBileseni
from app.services.rules import DUGUMLER, GECERLI, KOD_URETILDI

router = APIRouter()

OTURUM_YOK = "Oturum sona erdi, yeniden kurun"


def _bilesenler(db: Session, proje: Project) -> tuple[dict[str, DenemeBileseni | None], dict[str, Any], int]:
    surum = versions.current_version(db, proje)
    kayitlar = versions.katalog_kayitlari(db, surum.nodes)
    bilesenler: dict[str, DenemeBileseni | None] = {}
    for dugum in DUGUMLER:
        kimlik = versions.secilen_kimlik(surum.nodes.get(dugum))
        k = kayitlar.get(kimlik) if kimlik is not None else None
        bilesenler[dugum] = None if k is None else DenemeBileseni(
            dugum, k.name, k.langchain_class, k.deployment, dict(k.attributes), tuple(k.env_vars))
    return bilesenler, dict(surum.params), surum.version_no


def _uygunluk(db: Session, proje: Project):
    versions.refresh(db, proje)
    db.commit()
    bilesenler, params, surum_no = _bilesenler(db, proje)
    return uygunluk.evaluate(bilesenler, proje.status), bilesenler, params, surum_no


def _oturum_json(oturum: Oturum) -> dict[str, Any]:
    return {"oturum": oturum.kimlik, "durum": oturum.durum, "adim": oturum.adim, "hata": oturum.hata,
            "bilgiler": oturum.bilgiler, "parca_sayisi": oturum.parca_sayisi}


@router.get("/p/{belirtec}/deneme/uygunluk")
def deneme_uygunlugu(proje: OkunanProje, db: DbOturumu) -> dict[str, Any]:
    """FR-24 ve FR-26: düğmenin etkinliği, nedenler, FAISS bilgisi ve girilecek anahtar adları."""
    sonuc, *_ = _uygunluk(db, proje)
    return {"uygun": sonuc.uygun, "nedenler": sonuc.nedenler, "bilgiler": sonuc.bilgiler,
            "gerekli_anahtarlar": sonuc.gerekli_anahtarlar, "openrouter_anahtarlari": sonuc.openrouter_anahtarlari}


async def _dosyalari_oku(dosyalar: list[UploadFile]) -> tuple[list[hat.YuklenenDosya], int]:
    """Dosyaları belleğe okur; toplam sınır aşılınca okumayı bırakır (fazlası belleğe alınmaz)."""
    okunan, toplam = [], 0
    for dosya in dosyalar:
        icerik = await dosya.read(max(hat.EN_FAZLA_BAYT - toplam, 0) + 1)
        toplam += len(icerik)
        okunan.append(hat.YuklenenDosya(dosya.filename or "adsiz", icerik))
        if toplam > hat.EN_FAZLA_BAYT:
            break
    return okunan, toplam


def _anahtar_hatalari(ham: str, gerekli: list[str],
                      openrouter_ile: list[str]) -> tuple[dict[str, str], list[dict[str, Any]]]:
    """FR-26: gerekli bütün anahtarlar ya da OpenRouter seçeneğinin istediği bütün anahtarlar dolu olmalı.
    Hata ayrıntısında değer değil yalnızca ad geçer."""
    verilen = _anahtar_sozlugu(ham)
    if verilen is None:
        return {}, [{"field": "anahtarlar", "rule": "FR-26",
                     "message": "anahtarlar, anahtar adından değere giden bir JSON nesnesi olmalıdır."}]
    secenekler = [gerekli, openrouter_ile] if openrouter_ile else [gerekli]
    tam = next((s for s in secenekler if not _eksikler(verilen, s)), None)
    if tam is not None:
        return {ad: verilen[ad].strip() for ad in tam}, []
    # OpenRouter anahtarı girildiyse eksikler o seçeneğe göre söylenir.
    istenen = openrouter_ile if openrouter_ile and verilen.get(openrouter.ANAHTAR, "").strip() else gerekli
    return {}, [{"field": f"anahtarlar.{ad}", "rule": "FR-26", "message": f"{ad} anahtarı girilmelidir."}
                for ad in _eksikler(verilen, istenen)]


def _eksikler(verilen: dict[str, str], adlar: list[str]) -> list[str]:
    """Değeri boş veya hiç verilmemiş anahtar adları."""
    return [ad for ad in adlar if not verilen.get(ad, "").strip()]


def _anahtar_sozlugu(ham: str) -> dict[str, str] | None:
    """Anahtar alanını ad -> değer sözlüğüne çevirir; JSON nesnesi değilse veya değerler metin değilse None."""
    try:
        verilen = json.loads(ham)
    except json.JSONDecodeError:
        return None
    if not isinstance(verilen, dict) or not all(isinstance(v, str) for v in verilen.values()):
        return None
    return verilen


@router.post("/p/{belirtec}/deneme", status_code=status.HTTP_202_ACCEPTED)
async def deneme_ac(proje: OkunanProje, db: DbOturumu,
                    dosyalar: Annotated[list[UploadFile], File(description="1-5 doküman")] = None,  # noqa: B008
                    anahtarlar: Annotated[str, Form(description="JSON: anahtar adı -> değer")] = "{}"
                    ) -> dict[str, Any]:
    """Oturumu açar ve kurulumu arka planda başlatır (FR-25, FR-26, FR-27, BR-14, BR-15)."""
    sonuc, bilesenler, params, surum_no = _uygunluk(db, proje)
    if proje.status not in (GECERLI, KOD_URETILDI):
        raise ApiError(409, TRIAL_NOT_ALLOWED, "Deneme Alanı yalnızca GEÇERLİ veya KOD_ÜRETİLDİ projede açılır.",
                       [{"field": "status", "rule": "FR-24", "message": sonuc.nedenler[0]}])
    if not sonuc.uygun:
        raise ApiError(422, VALIDATION_ERROR, "Şema deneme alanında çalıştırılamaz.",
                       [{"field": "sema", "rule": "BR-14", "message": n} for n in sonuc.nedenler])
    okunan, toplam = await _dosyalari_oku(dosyalar or [])
    hatalar = hat.dosya_hatalari(okunan, toplam, bilesenler["N1"].attributes.get("formats", []))
    temiz_anahtarlar, anahtar_hatalari = _anahtar_hatalari(anahtarlar, sonuc.gerekli_anahtarlar,
                                                             sonuc.openrouter_anahtarlari)
    if hatalar or anahtar_hatalari:
        raise ApiError(422, VALIDATION_ERROR, "Deneme başlatılamadı.", hatalar + anahtar_hatalari)
    try:
        oturum = yonetici.ac(proje.id, surum_no, temiz_anahtarlar, sonuc.bilgiler)
    except oturumlar.DenemeDolu:
        raise ApiError(503, TRIAL_FULL, oturumlar.DOLU_MESAJI) from None

    def kurulum(o: Oturum):
        deneme_hatti = hat.DenemeHatti(bilesenler, params, o.anahtarlar, lambda adim: setattr(o, "adim", adim))
        return deneme_hatti, deneme_hatti.kur(okunan)

    yonetici.baslat(oturum, kurulum)
    return _oturum_json(oturum)


def _oturum(kimlik: str, proje: Project) -> Oturum:
    oturum = yonetici.getir(kimlik, proje.id)
    if oturum is None:
        raise ApiError(404, NOT_FOUND, OTURUM_YOK)
    return oturum


@router.get("/p/{belirtec}/deneme/{oturum_kimligi}")
def deneme_durumu(oturum_kimligi: str, proje: OkunanProje) -> dict[str, Any]:
    return _oturum_json(_oturum(oturum_kimligi, proje))


@router.post("/p/{belirtec}/deneme/{oturum_kimligi}/soru")
def deneme_sorusu(oturum_kimligi: str, proje: OkunanProje,
                  soru: Annotated[str, Body(embed=True, description="1-1000 karakter")]) -> dict[str, Any]:
    """FR-28: cevap ve kullanılan parçalar (dosya adı ve en fazla 300 karakterlik alıntı)."""
    temiz = soru.strip()
    if not hat.SORU_MIN <= len(temiz) <= hat.SORU_MAX:
        raise ApiError(422, VALIDATION_ERROR, "Soru 1 ile 1000 karakter arasında olmalıdır.",
                       [{"field": "soru", "rule": "FR-28", "message": "Soru 1 ile 1000 karakter arasında olmalıdır.",
                         "allowed": "1-1000 karakter"}])
    oturum = _oturum(oturum_kimligi, proje)
    if oturum.durum != oturumlar.HAZIR or oturum.hat is None:
        raise ApiError(409, TRIAL_NOT_READY, oturum.hata or "Deneme sistemi henüz hazır değil.")
    try:
        cevap, kaynaklar = oturum.hat.sor(temiz)
    except saglayicilar.YetkisizAnahtar:
        yonetici._hataya_gec(oturum, saglayicilar.YETKISIZ_MESAJI)
        raise ApiError(409, TRIAL_NOT_READY, saglayicilar.YETKISIZ_MESAJI) from None
    except saglayicilar.SaglayiciHatasi:
        raise ApiError(502, TRIAL_PROVIDER_ERROR, "Sağlayıcıdan cevap alınamadı, tekrar deneyin.") from None
    return {"cevap": cevap, "kaynaklar": [{"dosya": k.dosya, "alinti": k.alinti} for k in kaynaklar]}


@router.delete("/p/{belirtec}/deneme/{oturum_kimligi}", status_code=status.HTTP_204_NO_CONTENT)
def deneme_kapat(oturum_kimligi: str, proje: OkunanProje) -> Response:
    if not yonetici.kapat(oturum_kimligi, proje.id):
        raise ApiError(404, NOT_FOUND, OTURUM_YOK)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
