FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends tzdata && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY server.py metrics.py ./
COPY static ./static
RUN groupadd -g 10001 center && useradd -u 10001 -g center -M -s /usr/sbin/nologin center
USER 10001:10001
ENV PYTHONDONTWRITEBYTECODE=1 JECAMAVI_BIND=0.0.0.0 JECAMAVI_PORT=3680
EXPOSE 3680
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:3680/health',timeout=3)"
CMD ["python","server.py"]
