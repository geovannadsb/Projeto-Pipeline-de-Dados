# Projeto de Big Data — CEUB

Repositório desenvolvido para armazenar as atividades práticas da disciplina de **Big Data**, do Centro Universitário de Brasília (CEUB).

O projeto reúne implementações de tecnologias utilizadas em ambientes de Big Data, explorando comunicação entre serviços, processamento distribuído, mensageria e construção de pipelines de dados.

## Atividades desenvolvidas

### 1. Mensageria e processamento assíncrono com Celery

Atividade prática envolvendo Redis, RabbitMQ e Celery, com o objetivo de compreender mecanismos de comunicação entre aplicações e execução de tarefas assíncronas.

Foram desenvolvidos exercícios utilizando:

- Redis Pub/Sub;
- Redis como estrutura de fila;
- RabbitMQ com Python e Pika;
- Celery integrado ao Redis;
- Celery integrado ao RabbitMQ;
- Encadeamento de tarefas (*Celery Chain*).

**Arquivos:** [`celery/`](./celery/)

### 2. Pipeline de dados — AirQuality

Desenvolvimento de um pipeline de dados utilizando diferentes tecnologias para realizar a ingestão, o processamento e o armazenamento de dados.

O projeto utiliza o conjunto de dados `airquality.csv` e integra as seguintes ferramentas:

- **Apache Airflow:** orquestração das etapas do pipeline;
- **Apache Kafka:** ingestão e transmissão dos dados;
- **Apache Spark:** processamento e transformação dos registros;
- **MinIO:** armazenamento dos dados processados no formato Parquet;
- **Docker:** execução e comunicação entre os serviços.

O fluxo implementado consiste na leitura dos dados CSV, publicação dos registros em formato JSON no Kafka, processamento com Spark e armazenamento dos resultados em Parquet no MinIO.

A execução é organizada por uma DAG no Airflow, com etapas de criação do tópico, ingestão, processamento e validação da saída.

**Arquivos:** [`pipeline/`](./pipeline/)

## Tecnologias utilizadas

- Python
- Docker
- Apache Airflow
- Apache Kafka
- Apache Spark / PySpark
- MinIO
- Redis
- RabbitMQ
- Celery

## Organização do repositório

```text
Projeto-Pipeline-de-Dados/
│
├── celery/
│   └── Arquivos da atividade de mensageria e Celery
│
├── pipeline/
│   ├── airquality.csv
│   ├── kafka_producer_job.py
│   ├── pipeline_airquality_dag.py
│   ├── spark_process_job.py
│   └── README.md
│
└── README.md
```

## Objetivo

Aplicar, na prática, conceitos e ferramentas de Big Data, compreendendo como diferentes tecnologias podem trabalhar em conjunto para realizar a comunicação, a ingestão, o processamento, a orquestração e o armazenamento de dados.

---

## Autoras

- **Geovanna dos Santos Benedito**
- **Sophia Silva Melo**

**Disciplina:** Big Data  
**Instituição:** Centro Universitário de Brasília — CEUB
