# Spark Submit Commands

Este documento contém os comandos `spark-submit` para executar os jobs do projeto.

## Pré-requisitos

1. Build do projeto com Poetry:
```bash
poetry build
```

2. Certifique-se de que o Spark está configurado:
```bash
echo $SPARK_HOME
which spark-submit
```

3. Para jobs que acessam BigQuery, configure as credenciais:
```bash
export GOOGLE_APPLICATION_CREDENTIALS=/path/to/credentials.json
```

---

### 1. Process Trip Data (BigQuery)

Processa dados de viagem do BigQuery, filtrando por data e adicionando timestamp de processamento.

```bash
spark-submit \
    --master local \
    --py-files dist/data_transformations-*.whl \
    jobs/process_tripdata.py \
    'data_transformations/tripdata/input/' \
    'certificacao-2024-435515.demos.yellow_tripdata_processed'
```

**Parâmetros:**
- `INPUT_DATASET_PATH`: Caminho para dados de entrada (Parquet)
- `OUTPUT_TABLE`: Tabela BigQuery de destino (formato: `project.dataset.table`)

**Configuração:**
- Requer connector BigQuery: `spark-bigquery-with-dependencies_2.12:0.36.1`
- Requer bucket GCS temporário: `certificacao-2024-435515-temp`
- Requer credenciais do Google Cloud

---

### 2. Process Trip Location (BigQuery)

Enriquece dados de viagem com informações de zona (pickup e dropoff locations).

```bash
spark-submit \
    --master local \
    --py-files dist/data_transformations-*.whl \
    jobs/process_trip_location.py \
    'certificacao-2024-435515.demos.yellow_tripdata_2022-11_2023-02' \
    'certificacao-2024-435515.demos.taxi_zone' \
    'certificacao-2024-435515.demos.trip_with_zones'
```

---

## Executando com Docker

Se estiver usando o ambiente Docker:

1. **Entre no container:**
```bash
docker run -it \
    -v "$(pwd):/code" \
    --rm twenv /bin/bash
```

2. **Execute os comandos spark-submit** normalmente dentro do container.

---

### Configurações para BigQuery:

```bash
spark-submit \
    --master local \
    --packages com.google.cloud.spark:spark-bigquery-with-dependencies_2.12:0.36.1 \
    --conf "spark.driver.extraJavaOptions=-Duser.timezone=UTC" \
    --py-files dist/data_transformations-*.whl \
    jobs/process_trip_location.py \
    <args>
```