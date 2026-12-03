# Projeto Pipeline de Dados — AirQuality

**Disciplina:** Big Data — Centro Universitário de Brasília (CEUB)
**Professor:** Klayton R. Castro
**Autoras:** Geovanna dos Santos Benedito e Sophia Silva Melo

## 1. Problema

Dados de sensores de qualidade do ar (`airquality.csv`: CO, NO2, temperatura, umidade relativa e absoluta) chegam em arquivo CSV com valores em texto e data/hora em colunas separadas. O objetivo é construir um pipeline automatizado que leia esses dados, transporte-os por mensageria, trate os tipos e as datas e os grave em formato analítico (Parquet), pronto para consulta.

## 2. Arquitetura implementada

```text
airquality.csv -> Producer Python -> Kafka (tópico sensor_raw) -> Spark/PySpark -> MinIO (Parquet)
                          ^                  ^                         ^                ^
                          +------------- Apache Airflow (DAG) ---------+----------------+
```

Todos os contêineres se comunicam pela rede Docker `mybridge`.

## 3. Tecnologias e justificativas

| Tecnologia | Papel no pipeline | Por que foi usada |
|---|---|---|
| Docker / rede `mybridge` | Executa os serviços e permite que se encontrem pelo nome | Ambiente reproduzível e isolado |
| Apache Kafka | Recebe as mensagens JSON no tópico `sensor_raw` | Desacopla quem envia de quem processa |
| Producer Python (`kafka_producer_job.py`) | Lê o CSV e publica cada linha como JSON | Simula a chegada de dados dos sensores |
| Apache Spark / PySpark (`spark_process_job.py`) | Lê o Kafka em lote, interpreta o JSON, converte tipos e cria a coluna `timestamp` | Processamento distribuído e escalável |
| MinIO | Armazena a saída em Parquet (`s3a://air-quality/processed/airquality/`) | Data lake compatível com S3 |
| Parquet | Formato final | Colunar, compacto e com tipos preservados |
| Apache Airflow (`pipeline_airquality_dag.py`) | Orquestra e valida | Controla dependências e permite reexecução |

## 4. DAG `pipeline_final_airquality`

```text
create_kafka_topic -> run_producer -> run_spark_job -> validate_output
```

1. `create_kafka_topic`: cria o tópico `sensor_raw` (1 partição, fator de replicação 1), se ainda não existir.
2. `run_producer`: executa o Producer, que publica os registros em JSON.
3. `run_spark_job`: lê o tópico em lote (`spark.read.format("kafka")`), converte `CO`, `NO2`, `Temperature`, `Relative_Humidity` e `Absolute_Humidity` para `double`, monta o `timestamp` a partir de `Date` e `Time` e grava o Parquet.
4. `validate_output`: confirma que existem arquivos `.parquet` no caminho de saída do MinIO.

A execução é manual (sem agendamento).

## 5. Como executar

1. Criar a rede: `docker network create mybridge || true`
2. Subir, nesta ordem, cada ambiente com `docker compose up -d`: MinIO, Kafka, Spark (`--build`) e Airflow (`pre-setup.sh` e `post-setup.sh`).
3. No MinIO (`http://localhost:9001`, usuário e senha de laboratório `minioadmin`), criar o bucket `air-quality`.
4. Copiar `airquality.csv` e os scripts para as pastas montadas do Airflow e do Spark, conforme usado nos caminhos do código.
5. No Airflow (`http://localhost:8080`), ativar a DAG `pipeline_final_airquality` e executá-la manualmente.
6. Conferir os arquivos Parquet em `air-quality/processed/airquality/` no MinIO.

Observação: a DAG usa `docker exec` com os nomes dos contêineres (`kafka_kafka1_1`, `spark_spark_1`, `minio`). Esses nomes dependem do ambiente em que o projeto foi executado.

## 6. Resultados e evidências

- A DAG foi executada manualmente no Airflow. A primeira execução falhou na tarefa `run_spark_job`; após a correção, uma nova execução concluiu as quatro tarefas com sucesso (print abaixo).

![Execução da DAG no Airflow](Captura%20de%20tela%202026-12-02%20094718.png)

*Figura: DAG `pipeline_final_airquality` no Airflow. A primeira execução falhou em `run_spark_job` e a segunda concluiu as quatro tarefas.*

- Causa da falha da primeira execução e correção: a tarefa `run_spark_job` falhou na primeira execução e foi corrigida antes da segunda, que concluiu as quatro tarefas com sucesso.
- Limitação desta entrega: por problema na máquina usada no desenvolvimento (reinício do computador e perda do ambiente em execução) antes do envio, não foi possível refazer a captura dos demais registros (arquivos Parquet no MinIO, tópico no Kafka UI e lista de contêineres). Essas evidências podem ser reproduzidas seguindo a seção 5.

## 7. Extras no repositório

A pasta `celery/` reúne exercícios de mensageria e tarefas assíncronas (Redis Pub/Sub, RabbitMQ com Pika e Celery com Redis/RabbitMQ). São atividades da disciplina que não estão integradas a este pipeline.

## 8. Estrutura do projeto

```text
.
├── README.md
├── Captura de tela 2026-12-02 094718.png   # print da execução da DAG
├── pipeline/
│   ├── airquality.csv
│   ├── kafka_producer_job.py
│   ├── spark_process_job.py
│   └── pipeline_airquality_dag.py
└── celery/              # atividade de mensageria
```
