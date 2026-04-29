import os
from dataclasses import dataclass
from dataclasses import field

from utils_library.Configuration.meta_config import AbstractMetaConfig


@dataclass
class WhatsAppHandlerConfig(AbstractMetaConfig):
    max_retries: int = field(
        default=5,
        metadata={"docs": "Max retry attempts before DELIVERY_FAILED", "required": False},
    )
    retry_delay: float = field(
        default=2.0,
        metadata={"docs": "Delay between retries in seconds", "required": False},
    )
    metrics_port: int = field(
        default=9096,
        metadata={"docs": "Prometheus metrics port", "required": False},
    )


@dataclass
class WhatsAppClientConfig(AbstractMetaConfig):
    access_token: str = field(
        default="",
        metadata={"docs": "Meta WhatsApp Cloud API access token", "required": True, "hidden": True},
    )
    phone_number_id: str = field(
        default="",
        metadata={"docs": "Meta WhatsApp Business phone number ID", "required": True},
    )
    graph_api_version: str = field(
        default="v22.0",
        metadata={"docs": "Meta Graph API version", "required": False},
    )
    default_language: str = field(
        default="en_US",
        metadata={"docs": "Default WhatsApp template language code", "required": False},
    )
    timeout: float = field(
        default=30.0,
        metadata={"docs": "HTTP request timeout in seconds", "required": False},
    )
    reset_password_template: str = field(
        default="reset_password",
        metadata={"docs": "Approved WhatsApp template for reset_password", "required": False},
    )
    linkedin_disconnected_template: str = field(
        default="linkedin_disconnected",
        metadata={"docs": "Approved WhatsApp template for linkedin_disconnected", "required": False},
    )
    analytics_template: str = field(
        default="analytics_report",
        metadata={"docs": "Approved WhatsApp template for analytics", "required": False},
    )

    def template_name(self, template_id: str) -> str:
        mapping = {
            "reset_password": self.reset_password_template,
            "linkedin_disconnected": self.linkedin_disconnected_template,
            "analytics": self.analytics_template,
        }
        try:
            return mapping[template_id]
        except KeyError as exc:
            raise ValueError(f"Unknown WhatsApp template id: {template_id}") from exc


def _apply_env_aliases() -> None:
    aliases = [
        (WhatsAppHandlerConfig, "max_retries", "WHATSAPP_MAX_RETRIES"),
        (WhatsAppHandlerConfig, "retry_delay", "WHATSAPP_RETRY_DELAY"),
        (WhatsAppHandlerConfig, "metrics_port", "WHATSAPP_METRICS_PORT"),
        (WhatsAppClientConfig, "access_token", "WHATSAPP_ACCESS_TOKEN"),
        (WhatsAppClientConfig, "phone_number_id", "WHATSAPP_PHONE_NUMBER_ID"),
        (WhatsAppClientConfig, "graph_api_version", "WHATSAPP_GRAPH_API_VERSION"),
        (WhatsAppClientConfig, "default_language", "WHATSAPP_DEFAULT_LANGUAGE"),
        (WhatsAppClientConfig, "timeout", "WHATSAPP_TIMEOUT"),
        (
            WhatsAppClientConfig,
            "reset_password_template",
            "WHATSAPP_RESET_PASSWORD_TEMPLATE",
        ),
        (
            WhatsAppClientConfig,
            "linkedin_disconnected_template",
            "WHATSAPP_LINKEDIN_DISCONNECTED_TEMPLATE",
        ),
        (WhatsAppClientConfig, "analytics_template", "WHATSAPP_ANALYTICS_TEMPLATE"),
    ]
    for config_cls, setting_name, env_name in aliases:
        if env_name in os.environ:
            config_cls.set_setting(setting_name, os.environ[env_name])


_apply_env_aliases()

WHATSAPP_HANDLER_CONFIG = WhatsAppHandlerConfig()
WHATSAPP_CLIENT_CONFIG = WhatsAppClientConfig()
