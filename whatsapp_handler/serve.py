import os
import signal

import fire
from notification_registry import NotificationChannel
from utils_library.Logging.log import configure_logger
from utils_library.Logging.log import get_logger
from utils_library.RabbitMQ.correct_consumer import ThreadedRabbitConsumer
from utils_library.RabbitMQ.publisher import RabbitPublisher
from utils_library.RabbitMQ.rabbitmq import RABBIT_MQ_CONFIG

from whatsapp_handler.consumer import create_consumer

LOGGER = get_logger(__name__)


def serve(env: str = "local") -> None:
    os.environ["ENV"] = env
    LOGGER.info(f"Starting whatsapp-handler in '{env}' mode")

    with RabbitPublisher(RABBIT_MQ_CONFIG) as publisher:
        consumer = create_consumer(RABBIT_MQ_CONFIG, publisher)
        threaded = ThreadedRabbitConsumer(consumer)

        def _shutdown(signum, _frame) -> None:
            LOGGER.info(f"Received signal {signum}, shutting down gracefully...")
            threaded.stop()

        signal.signal(signal.SIGINT, _shutdown)
        signal.signal(signal.SIGTERM, _shutdown)

        LOGGER.info(
            f"WhatsApp handler started, listening on {NotificationChannel.WHATSAPP.queue_name}"
        )
        threaded.start()
        threaded.join()

    LOGGER.info("WhatsApp handler stopped")


if __name__ == "__main__":  # pragma: no cover
    configure_logger("whatsapp_handler", "INFO", json_logger=True)
    configure_logger(__name__, "INFO", json_logger=True)
    fire.Fire(serve)
