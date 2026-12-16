# domusgrex.ltd: FastAPI (uvicorn) serving the API, the built React SPA and the blog.
# PostgreSQL runs alongside (deploy/docker-compose.yml).

# ---- 1. build the SPA ----
FROM node:22-alpine AS web
WORKDIR /web
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --legacy-peer-deps --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

# ---- 2. the app ----
FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /usr/local/bin/uv
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/venv PATH="/opt/venv/bin:$PATH"
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY backend ./backend
COPY content ./content
COPY tests ./tests
COPY marketing/seo/30-day-content-plan.md ./marketing/seo/30-day-content-plan.md
COPY frontend/src ./frontend/src
COPY frontend/public ./frontend/public
COPY --from=web /web/dist ./frontend/dist
RUN useradd --system --uid 10001 domusgrex && chown -R domusgrex /app
USER domusgrex
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=4).status == 200 else 1)"
CMD ["uvicorn", "backend.server:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2", \
     "--proxy-headers", "--forwarded-allow-ips", "*"]
