FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.txt
# Yalnızca uygulama dosyaları kopyalanır; .env imaja girmez, docker run --env-file .env ile verilir.
COPY config.yaml .
COPY rag ./rag
CMD ["python", "-m", "rag.query", "--help"]
