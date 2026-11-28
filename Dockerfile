FROM python:3.11-slim

WORKDIR /app
COPY metrics.py dashboard.html index.html weekly-report.md ./
COPY data ./data

ENV PYTHONUNBUFFERED=1
EXPOSE 8080
CMD ["python", "-m", "http.server", "8080", "--directory", "/app"]
