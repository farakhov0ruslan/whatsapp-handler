from notification_registry import ChannelHandlerSettings
from notification_registry import NotificationChannel
from notification_registry import NotificationConsumer
from notification_registry import create_channel_consumer
from utils_library.RabbitMQ.publisher import RabbitPublisher
from utils_library.RabbitMQ.rabbitmq import RabbitMQConfig

from whatsapp_handler.config import WHATSAPP_HANDLER_CONFIG
from whatsapp_handler.processor import process_whatsapp_message


def _settings() -> ChannelHandlerSettings:
    return ChannelHandlerSettings(
        channel=NotificationChannel.WHATSAPP,
        max_retries=WHATSAPP_HANDLER_CONFIG.max_retries,
        retry_delay=WHATSAPP_HANDLER_CONFIG.retry_delay,
        failed_error_message="WhatsApp delivery failed after all retries",
    )


def create_consumer(
    rabbitmq_config: RabbitMQConfig,
    publisher: RabbitPublisher,
) -> NotificationConsumer:
    return create_channel_consumer(
        settings=_settings(),
        on_message=process_whatsapp_message,
        publisher=publisher,
        rabbitmq_config=rabbitmq_config,
    )
