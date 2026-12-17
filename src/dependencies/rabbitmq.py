import os
import pickle
import pika

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")


def publish_event(event: dict):
    connection = pika.BlockingConnection(pika.ConnectionParameters(RABBITMQ_HOST))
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