FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY server.py .

RUN useradd -m -u 1000 mcpuser && \
    chown -R mcpuser:mcpuser /app

USER mcpuser

ENV PORT=8080
EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "from mapepire_python.client.sql_job import SQLJob; import os; config = os.getenv('MAPEPIRE_CONFIG', './mapepire.ini'); section = os.getenv('MAPEPIRE_SECTION', 'mapepire'); SQLJob(config, section=section).__enter__().__exit__(None, None, None); print('OK')" || exit 1

CMD ["python", "server.py"]

# Made with Bob
