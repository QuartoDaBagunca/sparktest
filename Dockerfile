FROM datamechanics/spark:3.0.0-hadoop-3.2.0-java-11-scala-2.12-python-3.8-dm18

USER root:root

ENV YOUR_ENV='production' \
  PYTHONFAULTHANDLER=1 \
  PYTHONUNBUFFERED=1 \
  PYTHONHASHSEED=random \
  PIP_NO_CACHE_DIR=off \
  PIP_DISABLE_PIP_VERSION_CHECK=on \
  PIP_DEFAULT_TIMEOUT=100 \
  POETRY_NO_INTERACTION=1 \
  POETRY_VIRTUALENVS_CREATE=false \
  POETRY_CACHE_DIR='/var/cache/pypoetry' \
  POETRY_HOME='/usr/local' \
  POETRY_VERSION=1.4.2

# System deps:
RUN rm -f /etc/apt/sources.list.d/google-cloud-sdk.list && \
    apt-get update && \
    apt-get install -y --no-install-recommends \
        curl \
        gcc \
        g++ \
        build-essential \
        libpq-dev \
        zip \
        unzip \
        bash \
    && curl -sSL https://install.python-poetry.org | python3 - \
    && ln -s /usr/local/bin/poetry /usr/bin/poetry \
    && rm -rf /var/lib/apt/lists/*

# gcloud install
RUN apt-get update && \
    apt-get install -y apt-transport-https ca-certificates gnupg curl && \
    curl -fsSL https://packages.cloud.google.com/apt/doc/apt-key.gpg \
    | gpg --dearmor --batch --yes -o /usr/share/keyrings/cloud.google.gpg && \
    echo "deb [signed-by=/usr/share/keyrings/cloud.google.gpg] https://packages.cloud.google.com/apt cloud-sdk main" \
    | tee -a /etc/apt/sources.list.d/google-cloud-sdk.list && \
    apt-get update && \
    apt-get install -y google-cloud-cli && \
    rm -rf /var/lib/apt/lists/*

# Set Spark environment variables
ENV SPARK_HOME="/opt/spark"
ENV PATH="$SPARK_HOME/bin:$SPARK_HOME/sbin:$PATH"
ENV PYTHONPATH="$SPARK_HOME/python:$SPARK_HOME/python/lib/py4j-0.10.9-src.zip:$PYTHONPATH"
ENV PYSPARK_PYTHON=python3
ENV GOOGLE_APPLICATION_CREDENTIALS="/home/sparkuser/.config/gcloud/application_default_credentials.json"
# Copy only requirements to cache them in docker layer
WORKDIR /code
COPY poetry.lock pyproject.toml /code/

# Install dependencies
RUN poetry lock --no-update && \
    poetry install --no-interaction --no-ansi

# Copy jars and project files
COPY ./jars /opt/spark/jars
COPY . /code