
FROM python:3.12.15-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
ENV PIP_NO_CACHE_DIR=1
ENV HOME=/tmp

RUN python -m pip install --no-cache-dir pytest==9.2.0

WORKDIR /workspace

USER 65534:65534

ENTRYPOINT ["python", "-m", "pytest"]
