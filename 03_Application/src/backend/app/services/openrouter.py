"""OpenRouter seçeneği: N3 ve N7 modellerine tek bir OPENROUTER_API_KEY ile OpenAI uyumlu uç noktadan erişim.

Kullanıcı ya her modelin kendi anahtarını girer ya da yalnızca OpenRouter anahtarını. Env değişkeni
OPENROUTER_API_KEY olan katalog bileşenleri (ör. "Llama 3.1 8B (OpenRouter)") yalnızca OpenRouter'la çalışır.
"""
from collections.abc import Sequence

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
}


def yalniz_openrouter(env_vars: Sequence[str]) -> bool:
    return list(env_vars) == [ANAHTAR]


def model_adi(env_vars: Sequence[str], model: str | None) -> str | None:
    """Bileşen OpenRouter'dan kullanılabiliyorsa OpenRouter model kimliği, değilse None."""
    if yalniz_openrouter(env_vars):
        return model
    return KARSILIKLAR.get(model or "")
