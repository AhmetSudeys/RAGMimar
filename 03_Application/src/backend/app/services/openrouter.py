"""OpenRouter seçeneği: N3, N6 ve N7 modellerine tek bir OPENROUTER_API_KEY ile erişim.

N3 ve N7 OpenAI uyumlu uç noktaya OpenAI sınıflarıyla, N6 OpenRouter'ın /rerank uç noktasına bağlanır.

Kullanıcı ya her modelin kendi anahtarını girer ya da yalnızca OpenRouter anahtarını. Env değişkeni
OPENROUTER_API_KEY olan katalog bileşenleri (ör. "Llama 3.1 8B (OpenRouter)") yalnızca OpenRouter'la çalışır.
"""
from collections.abc import Sequence

import httpx

URL = "https://openrouter.ai/api/v1"
ANAHTAR = "OPENROUTER_API_KEY"
PAKET = "langchain-openai==1.8.7"

# Katalogdaki API modellerinin OpenRouter kimlikleri (openrouter.ai/api/v1/models, 8 Aralık 2026).
# shortcut: elle tutulan liste; kataloğa OpenRouter'da da bulunan yeni bir API modeli eklenince buraya da eklenir.
KARSILIKLAR = {
    "gpt-4o-mini": "openai/gpt-4o-mini",
    "claude-sonnet-4-5": "anthropic/claude-sonnet-4.5",
    "text-embedding-3-small": "openai/text-embedding-3-small",
    "text-embedding-3-large": "openai/text-embedding-3-large",
    "embed-english-v3.0": "cohere/embed-english-v3.0",
    # rerank-multilingual-v3.0 OpenRouter'da yok; yerine geçen çok dilli sürüm v3.5'tir.
    "rerank-multilingual-v3.0": "cohere/rerank-v3.5",
}
ZAMAN_ASIMI = 60


def yalniz_openrouter(env_vars: Sequence[str]) -> bool:
    return list(env_vars) == [ANAHTAR]


def model_adi(env_vars: Sequence[str], model: str | None) -> str | None:
    """Bileşen OpenRouter'dan kullanılabiliyorsa OpenRouter model kimliği, değilse None."""
    if yalniz_openrouter(env_vars):
        return model
    return KARSILIKLAR.get(model or "")


def yeniden_sirala(anahtar: str, model: str, soru: str, metinler: list[str], top_n: int) -> list[int]:
    """OpenRouter /rerank: metinlerin ilgiye göre sıralanmış indekslerini döndürür. HTTP hatası yükselir."""
    yanit = httpx.post(f"{URL}/rerank", headers={"Authorization": f"Bearer {anahtar}"}, timeout=ZAMAN_ASIMI,
                       json={"model": model, "query": soru, "documents": metinler, "top_n": top_n})
    yanit.raise_for_status()
    return [sonuc["index"] for sonuc in yanit.json()["results"]]
