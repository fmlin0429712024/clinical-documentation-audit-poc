# Build from the repo root:  docker build -f service/Dockerfile -t cdi-audit .
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=8080
WORKDIR /app
COPY service/requirements.txt service/
RUN pip install --no-cache-dir -r service/requirements.txt && useradd -r -u 10001 app
COPY plugin ./plugin
COPY data/batch ./data/batch
COPY service ./service
USER app
# The commit this image was built from. Every line in the log carries it.
ARG VERSION=local
ENV VERSION=$VERSION
# One worker: the page's memory is shared by its threads. Two minutes and more for a batch.
CMD exec gunicorn --chdir service --bind :$PORT --workers 1 --threads 8 --timeout 300 --no-control-socket web:app
