# Configurações do ambiente

Esta pasta reúne cópias dos principais arquivos de configuração utilizados no ambiente de laboratório do projeto de Big Data.

O objetivo é documentar os serviços e facilitar a compreensão da infraestrutura utilizada no desenvolvimento do projeto.

## Organização

| Pasta | Descrição |
|---|---|
| `airflow/` | Configurações do Airflow e sua conexão com o PostgreSQL. |
| `kafka/` | Configuração dos serviços Kafka, Zookeeper e Kafka UI. |
| `minio/` | Configuração do armazenamento de objetos MinIO. |
| `spark/` | Configuração do ambiente Apache Spark e suas dependências. |
| `streamlit/` | Arquivos utilizados para executar o dashboard complementar. |

## Variáveis de ambiente

Os arquivos `.env.example` apresentam as variáveis necessárias para configurar as credenciais dos serviços.

Para utilizar essas configurações:

1. Faça uma cópia do arquivo `.env.example` com o nome `.env` dentro da pasta do respectivo serviço.
2. Substitua os valores ilustrativos pelas credenciais definidas no ambiente.
3. Não compartilhe nem publique o arquivo `.env`.

Os arquivos `.env` estão protegidos pelo `.gitignore`.

## Observações sobre a infraestrutura

- Os serviços utilizam a rede Docker externa `mybridge`, criada previamente no ambiente de laboratório.
- O Airflow utiliza PostgreSQL como banco de metadados.
- O Scheduler do Airflow possui acesso ao Docker Socket para executar os comandos Docker utilizados pela DAG.
- O acesso ao Docker Socket concede privilégios elevados sobre o host. Essa configuração reproduz o ambiente de laboratório e exige cautela em ambientes de produção.
- As configurações são cópias de referência do ambiente utilizado na disciplina. Alguns serviços dependem de arquivos, volumes, redes e recursos externos que não estão integralmente representados nesta pasta.

## Integração com o projeto

O pipeline utiliza o Airflow para orquestrar as etapas, o Kafka para receber os registros, o Spark para processar os dados e o MinIO para armazenar os arquivos Parquet resultantes.

O CSV de origem é lido a partir de um volume disponibilizado ao Airflow. O MinIO é utilizado como destino dos dados processados.

O Streamlit apresenta um dashboard complementar para visualização dos dados, não fazendo parte das etapas obrigatórias de execução da DAG.

## Observação sobre o Spark

O Docker Compose do Spark utiliza diretórios externos (`notebooks/`, `data/` e `config/`) como volumes. Esses diretórios pertencem à estrutura do ambiente original de laboratório e não estão incluídos nesta cópia de referência.