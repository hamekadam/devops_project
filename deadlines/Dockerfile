FROM python:3.13-slim

# geen .pyc-bestanden, en logs meteen tonen
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEADLINES_DB=/data/deadlines.db

WORKDIR /app

# eerst enkel de requirements: zo kan Docker deze laag hergebruiken als enkel de code verandert
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py logic.py ./
COPY templates ./templates
COPY static ./static

# niet als root draaien
RUN useradd --create-home appuser && mkdir /data && chown appuser /data
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=10s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "app:create_app()"]
