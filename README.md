# whatsapp-handler

Consumer for `notification.whatsapp`.

The service receives `NotificationMessage` payloads from RabbitMQ, converts them with
`notification-registry` into WhatsApp template messages, and sends them through Meta
WhatsApp Cloud API.

## Scope

V1 supports approved WhatsApp template messages only. Free-form WhatsApp text messages
are intentionally not implemented because outbound business notifications usually need
pre-approved templates outside the 24-hour customer service window.

## Required configuration

- `WHATSAPP_ACCESS_TOKEN` - Meta Cloud API access token.
- `WHATSAPP_PHONE_NUMBER_ID` - Meta WhatsApp Business phone number ID.
- `WHATSAPP_GRAPH_API_VERSION` - Graph API version, default `v22.0`.
- `WHATSAPP_DEFAULT_LANGUAGE` - template language code, default `en_US`.
- `WHATSAPP_RESET_PASSWORD_TEMPLATE` - approved template for reset password.
- `WHATSAPP_LINKEDIN_DISCONNECTED_TEMPLATE` - approved template for LinkedIn disconnect.
- `WHATSAPP_ANALYTICS_TEMPLATE` - approved template for analytics report.
- `WHATSAPP_TIMEOUT` - HTTP timeout seconds, default `30.0`.
- `WHATSAPP_MAX_RETRIES` - RabbitMQ retry count, default `5`.
- `WHATSAPP_RETRY_DELAY` - retry delay seconds, default `2.0`.

## Local run

```bash
uv run python -m whatsapp_handler.serve local
```

## Tests

```bash
uv run pytest
```

Tests mock HTTP calls with `respx`; they do not call Meta.
