# syntax=docker/dockerfile:1
FROM python:3.13-alpine@sha256:9ef1a599f863231c3d91e941389bfdc4a2d6070557243d54df1a4e57015b960e AS dependencies
WORKDIR /build
COPY requirements.txt ./
RUN --mount=type=cache,target=/root/.cache/pip python -m venv /opt/venv && /opt/venv/bin/pip install --require-hashes -r requirements.txt
COPY app ./app
COPY tests ./tests
RUN /opt/venv/bin/python -m unittest discover -s tests -v \
    && rm -rf /opt/venv/lib/python3.13/site-packages/pip* \
    && rm -f /opt/venv/bin/pip /opt/venv/bin/pip3 /opt/venv/bin/pip3.13

FROM python:3.13-alpine@sha256:9ef1a599f863231c3d91e941389bfdc4a2d6070557243d54df1a4e57015b960e AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PATH="/opt/venv/bin:$PATH"
WORKDIR /app
RUN apk add --no-cache --upgrade \
        busybox=1.37.0-r32 \
        busybox-binsh=1.37.0-r32 \
        ssl_client=1.37.0-r32 \
        libcrypto3=3.5.10-r0 \
        libssl3=3.5.10-r0 \
    && rm -rf /usr/local/lib/python3.13/site-packages/pip* \
    && rm -f /usr/local/bin/pip /usr/local/bin/pip3 /usr/local/bin/pip3.13
COPY --from=dependencies /opt/venv /opt/venv
COPY --from=dependencies --chown=65532:65532 /build/app ./app
USER 65532:65532
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=5s --start-period=15s --retries=3 CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/ready', timeout=4)"]
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log", "--timeout-graceful-shutdown", "10"]
