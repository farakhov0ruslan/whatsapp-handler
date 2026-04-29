from abc import ABC
from abc import abstractmethod
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any
from typing import Literal
from typing import Optional

import httpx
from utils_library.Logging.log import get_logger

from whatsapp_handler.config import WhatsAppClientConfig

LOGGER = get_logger(__name__)


@dataclass
class WhatsAppResult:
    status: Literal["sent", "failed"]
    to: str
    message_id: Optional[str] = None
    status_code: Optional[int] = None
    error: Optional[str] = None
    error_type: Optional[str] = None
    timestamp: str = ""

    def __post_init__(self) -> None:
        if not self.timestamp:
            self.timestamp = datetime.now(UTC).isoformat()


class WhatsAppSender(ABC):
    @abstractmethod
    async def send_template(
        self,
        *,
        to_phone: str,
        template: dict[str, Any],
    ) -> WhatsAppResult:
        ...


class MetaWhatsAppSender(WhatsAppSender):
    """Send approved WhatsApp template messages via Meta Cloud API."""

    def __init__(self, config: WhatsAppClientConfig) -> None:
        self.config = config
        self._endpoint = (
            f"https://graph.facebook.com/{config.graph_api_version}/"
            f"{config.phone_number_id}/messages"
        )

    async def send_template(
        self,
        *,
        to_phone: str,
        template: dict[str, Any],
    ) -> WhatsAppResult:
        payload = {
            "messaging_product": "whatsapp",
            "to": to_phone,
            "type": "template",
            "template": template,
        }
        headers = {
            "Authorization": f"Bearer {self.config.access_token}",
            "Content-Type": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=self.config.timeout) as client:
                resp = await client.post(self._endpoint, json=payload, headers=headers)
                body = _response_json(resp)
                if resp.is_success:
                    message_id = _message_id(body)
                    LOGGER.info(
                        f"WhatsApp template accepted: to={to_phone}, "
                        f"status={resp.status_code}, message_id={message_id}"
                    )
                    return WhatsAppResult(
                        status="sent",
                        to=to_phone,
                        message_id=message_id,
                        status_code=resp.status_code,
                    )

                error = _error_message(body, resp.text)
                LOGGER.error(
                    f"WhatsApp API error: to={to_phone}, "
                    f"status={resp.status_code}, error={error}"
                )
                return WhatsAppResult(
                    status="failed",
                    to=to_phone,
                    status_code=resp.status_code,
                    error=error,
                    error_type=f"HTTP{resp.status_code}",
                )
        except httpx.HTTPError as e:
            LOGGER.error(f"WhatsApp HTTP error to {to_phone}: {e}")
            return WhatsAppResult(
                status="failed",
                to=to_phone,
                error=str(e),
                error_type=type(e).__name__,
            )


def _response_json(resp: httpx.Response) -> dict[str, Any]:
    try:
        parsed = resp.json()
    except ValueError:
        return {}
    return parsed if isinstance(parsed, dict) else {}


def _message_id(body: dict[str, Any]) -> str | None:
    messages = body.get("messages")
    if not messages:
        return None
    first = messages[0]
    return first.get("id") if isinstance(first, dict) else None


def _error_message(body: dict[str, Any], fallback: str) -> str:
    error = body.get("error")
    if isinstance(error, dict):
        return str(error.get("message") or error)
    return fallback[:500]
