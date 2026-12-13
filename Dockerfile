
FROM python:3.12-slim

WORKDIR /app

ENV APP_HOST=0.0.0.0

# Update system packages
RUN apt-get update && apt-get upgrade -y \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .

RUN python -m pip install --no-cache-dir --upgrade pip \
    && python -m pip install --no-cache-dir "setuptools>=78.1.1" \
    && python -m pip install --no-cache-dir -r requirements.txt

# Copy application source code
COPY app/ ./app/

# Copy Trivy security report
COPY trivy-current.json ./trivy-current.json

# Create database directory and non-root user
RUN mkdir -p /app/data \
    && useradd --create-home --shell /usr/sbin/nologin appuser \
    && chown -R appuser:appuser /app

USER appuser

EXPOSE 5000

# Check application health
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=3)"

CMD ["python", "-m", "app.main"]
