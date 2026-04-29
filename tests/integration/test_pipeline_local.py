from notification_registry import LocalNotificationClient
from notification_registry import NotificationChannel
from notification_registry import serialize_message

from whatsapp_handler.processor import process_whatsapp_message
from whatsapp_handler.sender import WhatsAppResult


class _Sender:
    def __init__(self):
        self.calls = []

    async def send_template(self, *, to_phone: str, template: dict) -> WhatsAppResult:
        self.calls.append({"to_phone": to_phone, "template": template})
        return WhatsAppResult(status="sent", to=to_phone, message_id="wamid.test")


def test_local_pipeline_collects_whatsapp_message(reset_password_message, whatsapp_client_config):
    sender = _Sender()
    client = LocalNotificationClient(
        handler=lambda _queue, body: process_whatsapp_message(
            body,
            sender=sender,
            config=whatsapp_client_config,
        )
    )

    with client:
        client._publish(NotificationChannel.WHATSAPP.queue_name, serialize_message(reset_password_message))

    assert client.published[0][0] == NotificationChannel.WHATSAPP.queue_name
    assert sender.calls[0]["template"]["name"] == "reset_password_tpl"
