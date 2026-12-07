# Pipeline de Dados — AirQuality

Esta pasta contém os arquivos responsáveis pela implementação do pipeline de dados de qualidade do ar, desenvolvido na disciplina de Big Data do CEUB.

## 1. Arquivos do projeto

| Arquivo | Descrição |
|---|---|
| `airquality.csv` | Arquivo CSV com os dados de qualidade do ar utilizados como origem. |
| `kafka_producer_job.py` | Lê os registros do CSV e publica mensagens JSON no Kafka. |
| `spark_process_job.py` | Consome os dados do Kafka, realiza as transformações e grava os resultados em Parquet no MinIO. |
| `pipeline_airquality_dag.py` | Define a DAG responsável por orquestrar as etapas do pipeline no Airflow. |

## 2. Fluxo de processamento

O processamento ocorre na seguinte sequência:

1. O Airflow inicia a execução da DAG.
2. O tópico `sensor_raw` é criado no Kafka, caso ainda não exista.
3. O Producer Python lê o arquivo `airquality.csv` e envia os registros em formato JSON.
4. O Spark consome as mensagens do Kafka e realiza o tratamento dos dados.
5. Os dados processados são armazenados em formato Parquet no MinIO.
6. O Airflow verifica a existência dos arquivos Parquet no local de armazenamento.

## 3. Transformações realizadas

Durante o processamento com PySpark:

- Os registros JSON são interpretados conforme um esquema definido.
- Os campos de concentração de CO e NO2, temperatura e umidade são convertidos para o tipo `double`.
- Os campos de data e hora são combinados em uma coluna chamada `timestamp`.
- O resultado é gravado em formato Parquet.

## 4. Armazenamento

Os arquivos processados são armazenados no MinIO, no bucket `air-quality`, no caminho:

`s3a://air-quality/processed/airquality/`

O formato Parquet permite armazenar os dados de maneira estruturada e adequada para consultas analíticas.

## 5. Orquestração com Airflow

A DAG utilizada no projeto é identificada como `pipeline_final_airquality`.

Suas tarefas são:

```text
create_kafka_topic
        |
        v
run_producer
        |
        v
run_spark_job
        |
        v
validate_output
```
A execução é iniciada manualmente pela interface do Airflow.

## 6. Observação sobre a origem dos dados

O Producer realiza a leitura diretamente do arquivo CSV disponibilizado no volume do contêiner do Airflow. O MinIO é utilizado como destino dos dados processados, armazenados em formato Parquet.
