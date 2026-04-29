import pytest
from notification_registry import serialize_message

from whatsapp_handler.processor import build_meta_template
from whatsapp_handler.processor import normalize_phone
from whatsapp_handler.processor import process_whatsapp_message
from whatsapp_handler.sender import WhatsAppResult


class _Sender:
    def __init__(self, result: WhatsAppResult):
        self.result = result
        self.calls = []

    async def send_template(self, *, to_phone: str, template: dict) -> WhatsAppResult:
        self.calls.append({"to_phone": to_phone, "template": template})
        return self.result


def test_build_meta_template_uses_config_template_name(reset_password_message, whatsapp_client_config):
    from notification_registry.processors.whatsapp import WhatsAppChannelProcessor

    processed = WhatsAppChannelProcessor.process(reset_password_message)
    template = build_meta_template(
        processed_body=processed.body,
        config=whatsapp_client_config,
    )

    assert template["name"] == "reset_password_tpl"
    assert template["language"]["code"] == "en_US"
    assert template["components"]


def test_normalize_phone_removes_non_digits():
    assert normalize_phone("8-999-123-45-67") == "89991234567"


def test_process_whatsapp_message_calls_sender(reset_password_message, whatsapp_client_config):
    sender = _Sender(
        WhatsAppResult(status="sent", to="89991234567", message_id="wamid.test")
    )

    process_whatsapp_message(
        serialize_message(reset_password_message),
        sender=sender,
        config=whatsapp_client_config,
    )

    assert len(sender.calls) == 1
    assert sender.calls[0]["to_phone"] == "79991234567"
    assert sender.calls[0]["template"]["name"] == "reset_password_tpl"


def test_process_whatsapp_message_raises_on_failed_sender(
    reset_password_message,
    whatsapp_client_config,
):
    sender = _Sender(
        WhatsAppResult(
            status="failed",
            to="89991234567",
            error="Bad template",
            error_type="HTTP400",
        )
    )

    with pytest.raises(RuntimeError, match="WhatsApp delivery failed"):
        process_whatsapp_message(
            serialize_message(reset_password_message),
            sender=sender,
            config=whatsapp_client_config,
        )
