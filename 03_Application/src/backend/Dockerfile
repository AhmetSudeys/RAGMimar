# RAGMimar API imajı. ARM64 ve AMD64'te çalışır.
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1     TIKTOKEN_CACHE_DIR=/opt/tiktoken

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

# BUG-09: Deneme Alanı parçalayıcısının kullandığı cl100k_base kodlaması imaja derlemede indirilir.
# Yoksa her yeni konteynerdeki ilk kurulum bu dosyayı internetten indirmeyi beklerdi.
RUN python -c "import tiktoken; tiktoken.get_encoding('cl100k_base')" && chmod -R a+rX /opt/tiktoken

RUN useradd --system --no-create-home --uid 10001 ragmimar
COPY --chown=ragmimar:ragmimar alembic.ini ./
COPY --chown=ragmimar:ragmimar alembic ./alembic
COPY --chown=ragmimar:ragmimar app ./app

USER ragmimar
EXPOSE 8000

# Uvicorn tek işçiyle çalışır: CR-01 deneme oturumları (anahtarlar ve indeks) sürecin belleğinde tutulur,
# birden fazla işçide istekler farklı süreçlere düşer ve oturum bulunamaz (GELISTIRME.md 15.3).
# Göçler her başlangıçta uygulanır, sonra API açılır. Uvicorn'un erişim logu kapalıdır;
# yerine belirteci maskeleyen uygulama logu kullanılır (NFR-12).
CMD ["sh", "-c", "python -m app.cli migrate && python -m app.cli seed --bos-ise && exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --no-access-log --proxy-headers --forwarded-allow-ips='*'"]
