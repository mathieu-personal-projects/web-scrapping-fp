import json
from src.config import settings
from src.core.logger import getLogger
from src.core.mongodb import MongoDBClient
from src.core.rabbitmq import RabbitMQ


_logger = getLogger("consumer")
def start_consumer() -> None:
    with MongoDBClient() as mongo:
        collection = mongo.get_collection(settings.MONGO_DB, settings.MONGO_COLLECTION)
        rabbitmq = RabbitMQ()

        def on_message(ch, method, properties, body) -> None:
            try:
                data = json.loads(body)
                _logger.info("Received page: %s", data.get("url"))
                result = collection.insert_one(data)
                _logger.info("Stored with _id: %s", result.inserted_id)
                ch.basic_ack(delivery_tag=method.delivery_tag)
            except Exception as exc:
                _logger.error("Failed to process message: %s", exc)
                ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

        try:
            rabbitmq.consume(settings.RABBITMQ_QUEUE, on_message)
        finally:
            rabbitmq.close()
