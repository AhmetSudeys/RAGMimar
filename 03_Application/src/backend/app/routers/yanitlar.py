"""Proje, şema, bulgu ve katalog yanıtlarının JSON biçimi. Belirteç hiçbir yanıtta yer almaz (POST hariç)."""
from typing import Any

from app.models import CatalogItem, Project, SchemaVersion
from app.services.estimate import Tahmin
from app.services.retention import remaining_days
from app.services.rules import DUGUMLER, Bulgu
from app.services.versions import Durum

SAKLAMA_BILGISI = "Son değişiklikten 30 gün sonra silinir"


def bilesen_json(kayit: CatalogItem) -> dict[str, Any]:
    return {
        "id": kayit.id,
        "name": kayit.name,
        "node_type": kayit.node_type,
        "attributes": kayit.attributes,
        "deployment": kayit.deployment,
        "langchain_class": kayit.langchain_class,
        "pip_package": kayit.pip_package,
        "env_vars": list(kayit.env_vars),
        "status": kayit.status,
    }


def proje_json(proje: Project) -> dict[str, Any]:
    return {
        "name": proje.name,
        "description": proje.description,
        "language": proje.language,
        "formats": list(proje.formats),
        "doc_count": proje.doc_count,
        "avg_pages": proje.avg_pages,
        "privacy": proje.privacy,
        "status": proje.status,
        "remaining_days": remaining_days(proje.last_modified_at),
        "retention_info": SAKLAMA_BILGISI,
        "created_at": proje.created_at.isoformat(),
        "last_modified_at": proje.last_modified_at.isoformat(),
    }


def bulgu_json(bulgu: Bulgu) -> dict[str, Any]:
    return {"rule_id": bulgu.rule_id, "severity": bulgu.severity, "node": bulgu.node, "message": bulgu.message,
            "measured": bulgu.measured, "allowed": bulgu.allowed}


def tahmin_json(tahmin: Tahmin) -> dict[str, Any]:
    """FR-20: GB metni ile hesaplamada kullanılan V ve vektör boyutu; hesaplanamazsa yalnızca metin."""
    return {"computed": tahmin.hesaplandi, "vector_count": tahmin.v, "dimension": tahmin.dimension,
            "size_bytes": tahmin.bayt, "size_gb": tahmin.gb, "text": tahmin.metin}


def surum_ozeti(surum: SchemaVersion) -> dict[str, Any]:
    return {"version": surum.version_no, "source": surum.source, "created_at": surum.created_at.isoformat()}


def durum_json(proje: Project, durum: Durum) -> dict[str, Any]:
    """Şema ekranının ihtiyaç duyduğu her şey: sürüm, seçimler, parametreler, bulgular, durum ve tahmin."""
    nodes: dict[str, Any] = {}
    for dugum in DUGUMLER:
        bilesen = durum.sema.nodes.get(dugum)
        nodes[dugum] = None if bilesen is None else {
            "component_id": bilesen.id, "name": bilesen.name, "deployment": bilesen.deployment,
            "status": bilesen.status,
        }
    return {
        **surum_ozeti(durum.surum),
        "nodes": nodes,
        "params": dict(durum.surum.params),
        "status": proje.status,
        "missing": durum.degerlendirme.missing,
        "findings": [bulgu_json(b) for b in durum.degerlendirme.findings],
        "estimate": tahmin_json(durum.tahmin),
        "remaining_days": remaining_days(proje.last_modified_at),
    }
