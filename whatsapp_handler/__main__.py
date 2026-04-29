import argparse
import asyncio
import json
import sys
from datetime import UTC
from datetime import datetime
from datetime import timedelta
from uuid import uuid4

from notification_registry import AnalyticsPayload
from notification_registry import LinkedInDisconnectedPayload
from notification_registry import NotificationChannel
from notification_registry import NotificationMessage
from notification_registry import NotificationMetadata
from notification_registry import NotificationPriority
from notification_registry import NotificationType
from notification_registry import ResetPasswordPayload
from notification_registry.models.base import PhoneNumber
from notification_registry.processors.whatsapp import WhatsAppChannelProcessor

from whatsapp_handler.config import WHATSAPP_CLIENT_CONFIG
from whatsapp_handler.processor import build_meta_template
from whatsapp_handler.processor import normalize_phone
from whatsapp_handler.sender import MetaWhatsAppSender

SAMPLE_PHONE = "8-999-123-45-67"


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="python -m whatsapp_handler",
        description="Build and optionally send sample WhatsApp template notifications.",
    )
    parser.add_argument(
        "notification_type",
        choices=["reset_password", "linkedin_disconnected", "analytics"],
        help="Sample notification type to build.",
    )
    parser.add_argument(
        "--phone",
        default=SAMPLE_PHONE,
        help="Recipient phone in registry format, for example 8-999-123-45-67.",
    )
    parser.add_argument(
        "--send",
        action="store_true",
        help="Actually call Meta Cloud API. Default only prints the request preview.",
    )
    args = parser.parse_args()

    message = _build_sample_message(args.notification_type, args.phone)
    processed = WhatsAppChannelProcessor.process(message)
    if processed is None or processed.template_id is None:
        raise RuntimeError(f"Cannot build WhatsApp template for {args.notification_type}")

    template = build_meta_template(
        template_id=processed.template_id,
        processed_body=processed.body,
        config=WHATSAPP_CLIENT_CONFIG,
    )
    request_preview = {
        "to": normalize_phone(processed.recipient),
        "template": template,
        "metadata": message.metadata.model_dump(mode="json"),
        "payload": message.payload.model_dump(mode="json"),
    }

    _write_json({"mode": "send" if args.send else "dry_run", "request": request_preview})

    if args.send:
        result = asyncio.run(
            MetaWhatsAppSender(WHATSAPP_CLIENT_CONFIG).send_template(
                to_phone=request_preview["to"],
                template=template,
            )
        )
        _write_json({"result": result.__dict__})
        if result.status == "failed":
            raise SystemExit(1)


def _build_sample_message(notification_type: str, phone: str) -> NotificationMessage:
    now = datetime.now(UTC)
    user_id = uuid4()
    recipient_phone = PhoneNumber(number=phone)

    if notification_type == NotificationType.RESET_PASSWORD:
        payload = ResetPasswordPayload(
            user_id=user_id,
            recipient_phone=recipient_phone,
            reset_url="https://example.com/reset?token=local-test-token",
            expires_at=now + timedelta(hours=1),
            user_name="Test User",
            user_ip="127.0.0.1",
            user_agent="manual-whatsapp-handler-test/1.0",
        )
    elif notification_type == NotificationType.LINKEDIN_DISCONNECTED:
        payload = LinkedInDisconnectedPayload(
            user_id=user_id,
            recipient_phone=recipient_phone,
            linkedin_profile_url=None,
            disconnected_at=now,
            reason="session_expired",
            error_message=None,
            reconnect_url="https://example.com/linkedin/reconnect",
            affected_campaigns=3,
            active_sequences=2,
        )
    elif notification_type == NotificationType.ANALYTICS:
        payload = AnalyticsPayload(
            user_id=user_id,
            recipient_phone=recipient_phone,
            report_type="weekly",
            period_start=now - timedelta(days=7),
            period_end=now,
            total_leads=100,
            active_campaigns=5,
            engagement_rate=42.5,
            report_url="https://example.com/reports/weekly",
        )
    else:
        raise ValueError(f"Unsupported sample notification type: {notification_type}")

    return NotificationMessage(
        metadata=NotificationMetadata(
            notification_type=NotificationType(notification_type),
            channel=NotificationChannel.WHATSAPP,
            priority=NotificationPriority.NORMAL,
        ),
        payload=payload,
    )


def _write_json(data: dict) -> None:
    sys.stdout.write(json.dumps(data, indent=2, ensure_ascii=False, default=str))
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
