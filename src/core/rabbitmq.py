import pika
from src.config import settings
from src.core.logger import getLogger


_logger = getLogger("rabbitmq")
class RabbitMQ:
    def __init__(self):
        self.user = settings.RABBITMQ_USER
        self.password = settings.RABBITMQ_PASSWORD
        self.host = settings.RABBITMQ_HOST
        self.port = settings.RABBITMQ_PORT
        self.connection = None
        self.channel = None
        self.connect()

    def connect(self):
        credentials = pika.PlainCredentials(self.user, self.password)
        parameters = pika.ConnectionParameters(host=self.host, port=self.port, credentials=credentials)
        self.connection = pika.BlockingConnection(parameters)
        self.channel = self.connection.channel()

    def close(self):
        if self.connection and not self.connection.is_closed:
            self.connection.close()

    def consume(self, queue_name: str, callback) -> None:
        if not self.channel:
            raise RuntimeError("Connection is not established.")
        self.channel.queue_declare(queue=queue_name, durable=True)
        self.channel.basic_qos(prefetch_count=1)
        self.channel.basic_consume(queue=queue_name, on_message_callback=callback, auto_ack=False)
        _logger.info("Waiting for messages on queue: %s", queue_name)
        self.channel.start_consuming()

    def publish(self, queue_name: str, message: str) -> None:
        if not self.channel:
            raise RuntimeError("Connection is not established.")
        self.channel.queue_declare(queue=queue_name, durable=True)
        self.channel.basic_publish(exchange='',
                                   routing_key=queue_name,
                                   body=message,
                                   properties=pika.BasicProperties(
                                       delivery_mode=2,  # make message persistent
                                   ))
        _logger.info(f"Sent message to queue {queue_name}: {message}")