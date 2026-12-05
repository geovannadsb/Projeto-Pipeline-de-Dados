# Projeto Pipeline de Dados — AirQuality

**Disciplina:** Big Data — Centro Universitário de Brasília (CEUB)  
**Professor:** Klayton R. Castro  
**Autoras:** Geovanna dos Santos Benedito e Sophia Silva Melo

## 1. Problema e objetivo

Dados de sensores de qualidade do ar são armazenados no arquivo `airquality.csv`, contendo informações como CO, NO2, temperatura e umidade relativa e absoluta.

O objetivo deste projeto é desenvolver um pipeline de dados automatizado, capaz de realizar a leitura dos registros, enviá-los por meio de mensageria, processá-los e armazenar os resultados em formato Parquet, adequado para consultas e análises.

## 2. Arquitetura implementada

O pipeline utiliza Apache Airflow para orquestrar as etapas, Python para a ingestão, Kafka para mensageria, Spark para processamento e MinIO para armazenamento.

```text
                    Apache Airflow
                    (Orquestração)
                           |
                           v
airquality.csv -> Producer Python -> Kafka
                                  (sensor_raw)
                                       |
                                       v
                                  Spark/PySpark
                                       |
                                       v
                                  MinIO (Parquet)
```

O arquivo CSV é lido diretamente pelo Producer Python, a partir do volume disponibilizado no contêiner do Airflow. O resultado do processamento é armazenado no MinIO.

Todos os contêineres utilizados na execução se comunicam pela rede Docker `mybridge`.

## 3. Tecnologias utilizadas

| Tecnologia | Função no projeto |
|---|---|
| Docker | Execução dos serviços em contêineres |
| Rede `mybridge` | Comunicação entre os contêineres |
| Apache Airflow | Orquestração e validação das etapas |
| Python | Leitura do CSV e publicação dos registros |
| Apache Kafka | Recebimento das mensagens JSON no tópico `sensor_raw` |
| Apache Spark / PySpark | Leitura, interpretação e transformação dos dados |
| MinIO | Armazenamento dos dados processados |
| Parquet | Formato de armazenamento final |

## 4. Funcionamento do pipeline

A DAG `pipeline_final_airquality` organiza a execução em quatro tarefas:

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

1. **create_kafka_topic:** cria o tópico `sensor_raw`, caso ainda não exista.
2. **run_producer:** executa o Producer Python, que lê o CSV e publica os registros como mensagens JSON no Kafka.
3. **run_spark_job:** utiliza Spark para consumir as mensagens do Kafka, interpretar os dados, converter os campos numéricos para `double`, combinar data e hora na coluna `timestamp` e gravar o resultado em Parquet.
4. **validate_output:** verifica se existem arquivos Parquet no caminho de saída do MinIO.

A execução da DAG é realizada manualmente, sem agendamento automático.

## 5. Resultados e evidências

O pipeline foi executado com sucesso no ambiente configurado. Na execução concluída, as quatro tarefas da DAG finalizaram com sucesso.

O processamento gerou arquivos Parquet no bucket `air-quality`, no caminho:

```text
processed/airquality/
```

As evidências disponíveis no repositório incluem:

- Histórico de execuções da DAG no Airflow;
- Registro dos contêineres Docker;
- Configuração da rede `mybridge`;
- Listagem dos arquivos Parquet armazenados no MinIO;
- Captura da execução da DAG no Airflow;
- Captura complementar do dashboard AirPulse.

### Evidências

**Execução da DAG no Airflow**

![Execução da DAG no Airflow](evidencias/evidencia-airflow-pipeline.png)

**Dashboard complementar AirPulse**

![Dashboard AirPulse](evidencias/dashboard-visao-geral-airpulse.png)

Os registros textuais e demais informações técnicas podem ser consultados diretamente na pasta [`evidencias/`](evidencias/).

## 6. Observações sobre a execução

Durante o desenvolvimento, ocorreu uma execução malsucedida da DAG. Posteriormente, uma nova execução foi concluída com sucesso, incluindo as etapas de criação do tópico, ingestão, processamento e validação da saída.

Os horários registrados nos arquivos de execução do Airflow estão em UTC. Para conversão ao horário de Brasília, deve-se considerar UTC−3.

## 7. Atividades complementares

A pasta `celery/` reúne exercícios de mensageria e tarefas assíncronas realizados na disciplina, utilizando Redis Pub/Sub, RabbitMQ com Pika e Celery com Redis e RabbitMQ.

Essas atividades são independentes e não estão integradas ao pipeline principal de qualidade do ar.

O dashboard AirPulse também é apresentado como complemento visual, não sendo uma das etapas obrigatórias do pipeline.

## 8. Estrutura do projeto

```text
Projeto-Pipeline-de-Dados/
├── README.md
├── pipeline/
│   ├── airquality.csv
│   ├── kafka_producer_job.py
│   ├── spark_process_job.py
│   └── pipeline_airquality_dag.py
├── celery/
│   └── ...
└── evidencias/
    ├── airflow-execucoes.txt
    ├── containers.txt
    ├── dashboard-visao-geral-airpulse.png
    ├── evidencia-airflow-pipeline.png
    ├── minio-parquet.txt
    └── rede-mybridge.json
```

## 9. Repositório

O código-fonte, os arquivos do projeto e as evidências estão disponíveis em:

[GitHub — Projeto Pipeline de Dados](https://github.com/geovannadsb/Projeto-Pipeline-de-Dados)
