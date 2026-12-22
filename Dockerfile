FROM python:3.13.18-slim-trixie AS builder

WORKDIR /build

COPY requirements.txt .
RUN pip install --no-cache-dir --disable-pip-version-check --prefix=/install -r requirements.txt


FROM python:3.13.18-slim-trixie

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /srv

# The running app never needs pip, so remove it and the packages bundled inside it.
RUN pip uninstall --yes pip

COPY --from=builder /install /usr/local
COPY app ./app

ARG GIT_SHA=dev
ENV GIT_SHA=$GIT_SHA

# A numeric, unprivileged user that owns none of the application files.
USER 10001:10001

EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=2)"]

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-server-header"]
