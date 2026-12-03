from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta

default_args = {
    "owner": "bigdata",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="pipeline_final_airquality",
    description="Pipeline MinIO -> Kafka -> Spark -> MinIO Parquet",
    default_args=default_args,
    start_date=datetime(2026, 1, 1),
    schedule_interval=None,
    catchup=False,
) as dag:

    create_kafka_topic = BashOperator(
        task_id="create_kafka_topic",
        bash_command=(
            "docker exec kafka_kafka1_1 "
            "kafka-topics --bootstrap-server kafka1:9092 "
            "--create --if-not-exists "
            "--topic sensor_raw --partitions 1 --replication-factor 1"
        ),
    )

    run_producer = BashOperator(
        task_id="run_producer",
        bash_command="python3 /opt/airflow/dags/scripts/kafka_producer_job.py",
    )

    run_spark_job = BashOperator(
        task_id="run_spark_job",
        bash_command=(
            "docker exec spark_spark_1 "
            "spark-submit "
            "--packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.8 "
            "/home/jovyan/work/spark_process_job.py"
        ),
        execution_timeout=timedelta(minutes=30),
    )

    validate_output = BashOperator(
        task_id="validate_output",
        bash_command=(
            "docker exec minio mc ls --recursive "
            "local/air-quality/processed/airquality/ "
            "| grep -q '\\.parquet'"
        ),
    )

    create_kafka_topic >> run_producer >> run_spark_job >> validate_output
