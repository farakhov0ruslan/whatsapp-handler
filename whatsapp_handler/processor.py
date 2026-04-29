import asyncio
import json
import re

from notification_registry import deserialize_message
from notification_registry.processors.whatsapp import WhatsAppChannelProcessor
from utils_library.Logging.log import get_logger

from whatsapp_handler.config import WHATSAPP_CLIENT_CONFIG
from whatsapp_handler.config import WhatsAppClientConfig
from whatsapp_handler.sender import MetaWhatsAppSender
from whatsapp_handler.sender import WhatsAppSender

LOGGER = get_logger(__name__)

_SENDER = MetaWhatsAppSender(WHATSAPP_CLIENT_CONFIG)


def build_meta_template(
    *,
    processed_body: str,
    config: WhatsAppClientConfig,
) -> dict:
    data = json.loads(processed_body)
    template_id = data["template_id"]
    return {
        "name": config.template_name(template_id),
        "language": {"code": config.default_language},
        "components": data.get("components", []),
    }


def normalize_phone(phone: str) -> str:
    return re.sub(r"\D", "", phone)


def process_whatsapp_message(
    body: bytes,
    *,
    sender: WhatsAppSender | None = None,
    config: WhatsAppClientConfig = WHATSAPP_CLIENT_CONFIG,
) -> None:
    message = deserialize_message(body)
    LOGGER.info(
        f"Processing WhatsApp notification: type={message.metadata.notification_type}, "
        f"id={message.metadata.notification_id}"
    )

    processed = WhatsAppChannelProcessor.process(message)
    if processed is None:
        raise RuntimeError(
            f"No WhatsApp processor for type={message.metadata.notification_type}"
        )

    template = build_meta_template(
        processed_body=processed.body,
        config=config,
    )
    delivery_sender = sender or _SENDER

    try:
        result = asyncio.run(
            delivery_sender.send_template(
                to_phone=normalize_phone(processed.recipient),
                template=template,
            )
        )
    except Exception as exc:
        LOGGER.exception(f"Unexpected error sending WhatsApp to {processed.recipient}: {exc}")
        raise

    if result.status == "failed":
        LOGGER.error(
            f"WhatsApp delivery failed to {processed.recipient}: "
            f"[{result.error_type}] {result.error}"
        )
        raise RuntimeError(
            f"WhatsApp delivery failed to {processed.recipient}: {result.error}"
        )

    LOGGER.info(
        f"WhatsApp sent: to={processed.recipient}, "
        f"id={message.metadata.notification_id}, message_id={result.message_id}"
    )
