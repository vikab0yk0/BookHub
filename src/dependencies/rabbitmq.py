import os
import pickle
import pika

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")
RABBITMQ_PORT = int(os.getenv("RABBITMQ_PORT", 5672))


def publish_event(event: dict):
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=RABBITMQ_HOST, port=RABBITMQ_PORT)
    )
    channel = connection.channel()

    channel.queue_declare(queue="book_events", durable=True)

    message_body = pickle.dumps(event)

    channel.basic_publish(
        exchange="",
        routing_key="book_events",
        body=message_body,
        properties=pika.BasicProperties(
            delivery_mode=2,
        ),
    )
    print(f"[FastAPI -> RabbitMQ] Отправлено событие: {event}")
    connection.close()