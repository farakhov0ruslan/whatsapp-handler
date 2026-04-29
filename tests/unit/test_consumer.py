from notification_registry import NotificationChannel
from notification_registry import NotificationType
from notification_registry import deserialize_message
from notification_registry import serialize_message

from whatsapp_handler.consumer import create_consumer
from whatsapp_handler.processor import process_whatsapp_message


class TestCreateConsumer:
    def test_queue_is_whatsapp(self, mocker):
        consumer_cls = mocker.patch("notification_registry.channel_handler.NotificationConsumer")

        create_consumer(mocker.Mock(name="rabbit_config"), mocker.Mock(name="publisher"))

        assert consumer_cls.call_args.kwargs["queue_name"] == NotificationChannel.WHATSAPP.queue_name

    def test_on_message_is_process_whatsapp_message(self, mocker):
        consumer_cls = mocker.patch("notification_registry.channel_handler.NotificationConsumer")

        create_consumer(mocker.Mock(name="rabbit_config"), mocker.Mock(name="publisher"))

        assert consumer_cls.call_args.kwargs["on_message"] is process_whatsapp_message

    def test_rabbitmq_config_forwarded(self, mocker):
        consumer_cls = mocker.patch("notification_registry.channel_handler.NotificationConsumer")
        config = mocker.Mock(name="rabbit_config")

        create_consumer(config, mocker.Mock(name="publisher"))

        assert consumer_cls.call_args.kwargs["rabbitmq_config"] is config


class TestDeliveryFailedCallback:
    def test_max_retries_publishes_delivery_failed(self, mocker, reset_password_message):
        consumer_cls = mocker.patch("notification_registry.channel_handler.NotificationConsumer")
        publisher = mocker.Mock(name="publisher")
        create_consumer(mocker.Mock(name="rabbit_config"), publisher)
        on_max_retries = consumer_cls.call_args.kwargs["on_max_retries"]

        on_max_retries(serialize_message(reset_password_message), None)

        publisher.publish.assert_called_once()
        assert publisher.publish.call_args.kwargs["queue"] == NotificationChannel.PLATFORM.queue_name
        raw = publisher.publish.call_args.kwargs["message"].encode()
        failed = deserialize_message(raw)
        assert failed.metadata.notification_type == NotificationType.DELIVERY_FAILED
        assert failed.payload.original_channel == NotificationChannel.WHATSAPP.value
