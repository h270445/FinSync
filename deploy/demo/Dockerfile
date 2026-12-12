# The public live demo (ADR 0016): the web app and the API in one image, on synthetic data that is seeded
# again at every start and every night. Build from the repository root:
#   docker build -f deploy/demo/Dockerfile -t finsync-demo .
#   docker run --rm -p 8080:8080 finsync-demo        # then http://localhost:8080
# Deployment on Render: render.yaml and docs/guides/live-demo.md.

# 1. The web app, built with the demo notice (sign-in details, sample export) switched on.
FROM node:22-slim AS web
WORKDIR /web
COPY web/package.json web/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY web/ ./
ENV VITE_FINSYNC_DEMO=1
RUN npm run build

# 2. The API, which also hands out the built web app.
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY finsync ./finsync
COPY --from=web /web/dist ./web
COPY deploy/demo/robots.txt ./web/robots.txt
COPY deploy/demo/start.sh ./start.sh
# A user without rights outside its own folders; the seed writes the day's bank export next to the web app.
RUN useradd --system --uid 10001 finsync && chown -R finsync /app/web && chmod +x /app/start.sh
USER finsync
ENV PYTHONUNBUFFERED=1 PORT=8080
EXPOSE 8080
CMD ["/app/start.sh"]
