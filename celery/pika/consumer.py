import pika

conn = pika.BlockingConnection(
    pika.ConnectionParameters('rabbitmq')
)

ch = conn.channel()
ch.queue_declare(queue='fila_demo')

def callback(ch, method, props, body):
    print("Recebido:", body.decode())

ch.basic_consume(
    queue='fila_demo',
    on_message_callback=callback,
    auto_ack=True
)

print("Aguardando mensagens...")
ch.start_consuming()
