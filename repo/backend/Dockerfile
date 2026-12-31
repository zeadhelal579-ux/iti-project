# Optional (Plan B if Vercel does not fit). Build from the REPO ROOT so requirements.txt is in the context:
#   docker build -f backend/Dockerfile -t house-price-api .
#   docker run -p 8000:8000 house-price-api
# Use the same Python minor version as your training environment.
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY backend ./backend
WORKDIR /app/backend

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')" || exit 1

# backend/app/core/config.py resolves model paths from its own location (/app/backend), so no path env vars are needed.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
