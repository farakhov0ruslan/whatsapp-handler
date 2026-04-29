from datetime import UTC
from datetime import datetime
from datetime import timedelta

import pytest
from notification_registry import AnalyticsPayload
from notification_registry import LinkedInDisconnectedPayload
from notification_registry import NotificationChannel
from notification_registry import NotificationMessage
from notification_registry import NotificationMetadata
from notification_registry import NotificationPriority
from notification_registry import NotificationType
from notification_registry import ResetPasswordPayload
from polyfactory import Use
from polyfactory.factories.pydantic_factory import ModelFactory

from whatsapp_handler.config import WhatsAppClientConfig

PHONE = "+79991234567"


class ResetPasswordPayloadFactory(ModelFactory[ResetPasswordPayload]):
    reset_url = "https://example.com/reset?token=abc"
    expires_at = Use(lambda: datetime.now(UTC) + timedelta(hours=1))
    user_name = "Test User"
    user_ip = "127.0.0.1"
    user_agent = "test/1.0"


class AnalyticsPayloadFactory(ModelFactory[AnalyticsPayload]):
    report_type = "weekly"
    period_start = Use(lambda: datetime.now(UTC) - timedelta(days=7))
    period_end = Use(lambda: datetime.now(UTC))
    total_leads = 100
    active_campaigns = 5
    engagement_rate = 42.5
    report_url = "https://example.com/reports/1"


class LinkedInDisconnectedPayloadFactory(ModelFactory[LinkedInDisconnectedPayload]):
    reconnect_url = "https://example.com/linkedin/reconnect"
    disconnected_at = Use(lambda: datetime.now(UTC))
    reason = "session_expired"
    affected_campaigns = 3
    active_sequences = 2
    linkedin_profile_url = None
    error_message = None


def build_message(
    payload,
    notification_type: NotificationType,
    channel: NotificationChannel = NotificationChannel.WHATSAPP,
    recipient_address: str = PHONE,
) -> NotificationMessage:
    return NotificationMessage(
        metadata=NotificationMetadata(
            notification_type=notification_type,
            channel=channel,
            priority=NotificationPriority.NORMAL,
            recipient_address=recipient_address,
        ),
        payload=payload,
    )


@pytest.fixture
def whatsapp_client_config():
    WhatsAppClientConfig.set_setting("access_token", "test-token")
    WhatsAppClientConfig.set_setting("phone_number_id", "123456789")
    WhatsAppClientConfig.set_setting("graph_api_version", "v22.0")
    WhatsAppClientConfig.set_setting("default_language", "en_US")
    WhatsAppClientConfig.set_setting("reset_password_template", "reset_password_tpl")
    WhatsAppClientConfig.set_setting(
        "linkedin_disconnected_template",
        "linkedin_disconnected_tpl",
    )
    WhatsAppClientConfig.set_setting("analytics_template", "analytics_tpl")
    WhatsAppClientConfig.set_setting("timeout", 5.0)
    return WhatsAppClientConfig()


@pytest.fixture
def reset_password_payload():
    return ResetPasswordPayloadFactory.build()


@pytest.fixture
def reset_password_message(reset_password_payload):
    return build_message(reset_password_payload, NotificationType.RESET_PASSWORD)


@pytest.fixture
def analytics_message():
    return build_message(AnalyticsPayloadFactory.build(), NotificationType.ANALYTICS)


@pytest.fixture
def linkedin_disconnected_message():
    return build_message(
        LinkedInDisconnectedPayloadFactory.build(),
        NotificationType.LINKEDIN_DISCONNECTED,
    )
