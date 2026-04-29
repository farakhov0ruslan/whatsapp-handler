import asyncio
import json

import httpx
import respx

from whatsapp_handler.sender import MetaWhatsAppSender


def _url(config):
    return (
        f"https://graph.facebook.com/{config.graph_api_version}/"
        f"{config.phone_number_id}/messages"
    )


def _template():
    return {
        "name": "reset_password_tpl",
        "language": {"code": "en_US"},
        "components": [],
    }


class TestMetaWhatsAppSender:
    def test_sends_correct_endpoint_auth_and_payload(self, whatsapp_client_config):
        with respx.mock(assert_all_called=True) as mock:
            route = mock.post(_url(whatsapp_client_config)).mock(
                return_value=httpx.Response(
                    200,
                    json={"messages": [{"id": "wamid.test"}]},
                )
            )
            result = asyncio.run(
                MetaWhatsAppSender(whatsapp_client_config).send_template(
                    to_phone="89991234567",
                    template=_template(),
                )
            )

        request = route.calls.last.request
        assert result.status == "sent"
        assert result.message_id == "wamid.test"
        assert request.headers["authorization"] == "Bearer test-token"
        body = json.loads(request.content)
        assert body["messaging_product"] == "whatsapp"
        assert body["to"] == "89991234567"
        assert body["type"] == "template"
        assert body["template"]["name"] == "reset_password_tpl"

    def test_returns_failed_on_4xx(self, whatsapp_client_config):
        with respx.mock(assert_all_called=True) as mock:
            mock.post(_url(whatsapp_client_config)).mock(
                return_value=httpx.Response(
                    400,
                    json={"error": {"message": "Bad template"}},
                )
            )
            result = asyncio.run(
                MetaWhatsAppSender(whatsapp_client_config).send_template(
                    to_phone="89991234567",
                    template=_template(),
                )
            )

        assert result.status == "failed"
        assert result.status_code == 400
        assert result.error_type == "HTTP400"
        assert "Bad template" in result.error

    def test_returns_failed_on_network_error(self, whatsapp_client_config):
        with respx.mock(assert_all_called=True) as mock:
            mock.post(_url(whatsapp_client_config)).mock(
                side_effect=httpx.ConnectError("refused")
            )
            result = asyncio.run(
                MetaWhatsAppSender(whatsapp_client_config).send_template(
                    to_phone="89991234567",
                    template=_template(),
                )
            )

        assert result.status == "failed"
        assert result.error_type == "ConnectError"
