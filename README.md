# Projeto Pipeline de Dados

Repositório destinado às atividades práticas da disciplina de Big Data do CEUB.

## Objetivo

Reunir e documentar os exercícios desenvolvidos durante a disciplina, envolvendo ferramentas e tecnologias utilizadas em processamento, integração e mensageria de dados.

## Atividades

### 1. Mensageria com Redis, RabbitMQ e Celery

Atividade prática que aborda:

- Redis com Pub/Sub;
- Redis utilizando listas como filas;
- RabbitMQ com Python e Pika;
- Celery com Redis;
- Celery com RabbitMQ;
- Encadeamento de tarefas com Celery (Chain).

Os arquivos e as instruções específicas estão disponíveis na pasta [celery/](./celery/).

## Tecnologias utilizadas

- Python
- Redis
- RabbitMQ
- Celery
- Docker
- Docker Compose

## Organização do repositório

```text
Projeto-Pipeline-de-Dados/
├── celery/
│   ├── pika/
│   ├── README.md
│   ├── app.py
│   ├── celery_redis.py
│   ├── celery_rabbit.py
│   ├── docker-compose.yml
│   ├── Dockerfile
│   └── requirements.txt
└── README.md
