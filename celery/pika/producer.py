import pika

conn = pika.BlockingConnection(
    pika.ConnectionParameters('rabbitmq')
)

ch = conn.channel()
ch.queue_declare(queue='fila_demo')

ch.basic_publish(
    exchange='',
    routing_key='fila_demo',
    body='mensagem via lib pika'
)

print("Mensagem enviada com sucesso!")
conn.close()
