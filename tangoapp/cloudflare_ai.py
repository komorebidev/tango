import logging
import os
import time

import requests

from ai_credits import record_ai_usage

DEFAULT_MODEL = "@cf/qwen/qwen3.8-27b"
CLOUDFLARE_API_URL = (
    "https://api.cloudflare.com/client/v4/accounts/"
    "{account_id}/ai/run/{model}"
)

logger = logging.getLogger(__name__)
CONNECT_TIMEOUT_SECONDS = float(os.getenv("CLOUDFLARE_AI_CONNECT_TIMEOUT", "10"))
READ_TIMEOUT_SECONDS = float(os.getenv("CLOUDFLARE_AI_READ_TIMEOUT", "75"))


def _reported_neuron_usage(response, payload, ai_result):
    """Read Cloudflare's per-request usage when the response provides it.

    `cf-ai-neurons` and `usage.neurons` are currently observed response
    fields, not a documented quota API. Do not estimate a value if absent.
    """
    header_value = response.headers.get("cf-ai-neurons")
    if header_value not in (None, ""):
        return header_value

    for container in (payload, ai_result):
        if not isinstance(container, dict):
            continue
        usage = container.get("usage")
        if isinstance(usage, dict) and usage.get("neurons") is not None:
            return usage["neurons"]
    return None


def run_ai(messages: list[dict]) -> dict:
    """Send a chat request to Cloudflare Workers AI and log each network stage."""
    account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
    api_token = os.getenv("CLOUDFLARE_API_TOKEN")

    if not account_id or not api_token:
        raise RuntimeError("Cloudflare AI credentials are not configured.")

    url = CLOUDFLARE_API_URL.format(account_id=account_id, model=DEFAULT_MODEL)
    started = time.perf_counter()
    logger.info(
        "[cloudflare-ai] request_started model=%s messages=%s connect_timeout=%ss read_timeout=%ss",
        DEFAULT_MODEL,
        len(messages),
        CONNECT_TIMEOUT_SECONDS,
        READ_TIMEOUT_SECONDS,
    )

    try:
        response = requests.post(
            url,
            headers={
                "Authorization": f"Bearer {api_token}",
                "Content-Type": "application/json",
            },
            json={"messages": messages},
            timeout=(CONNECT_TIMEOUT_SECONDS, READ_TIMEOUT_SECONDS),
        )
        elapsed = time.perf_counter() - started
        logger.info(
            "[cloudflare-ai] http_response status=%s elapsed_seconds=%.2f",
            response.status_code,
            elapsed,
        )
        response.raise_for_status()
    except requests.Timeout:
        logger.exception(
            "[cloudflare-ai] timeout elapsed_seconds=%.2f connect_timeout=%ss read_timeout=%ss",
            time.perf_counter() - started,
            CONNECT_TIMEOUT_SECONDS,
            READ_TIMEOUT_SECONDS,
        )
        raise
    except requests.RequestException:
        logger.exception(
            "[cloudflare-ai] http_request_failed elapsed_seconds=%.2f",
            time.perf_counter() - started,
        )
        raise

    try:
        result = response.json()
    except ValueError:
        logger.exception(
            "[cloudflare-ai] invalid_json elapsed_seconds=%.2f",
            time.perf_counter() - started,
        )
        raise RuntimeError("Cloudflare AI returned a response that was not valid JSON.") from None

    if not result.get("success"):
        errors = result.get("errors")
        logger.error(
            "[cloudflare-ai] provider_error elapsed_seconds=%.2f errors=%r",
            time.perf_counter() - started,
            errors,
        )
        raise RuntimeError(f"Cloudflare AI request failed: {errors}")

    ai_result = result.get("result", {})
    usage = _reported_neuron_usage(response, result, ai_result)
    try:
        record_ai_usage(usage)
    except Exception:
        # Credit bookkeeping must never turn a successful inference into a failed request.
        logger.exception("[cloudflare-ai] could_not_record_usage usage=%r", usage)

    logger.info(
        "[cloudflare-ai] request_succeeded elapsed_seconds=%.2f reported_usage=%s",
        time.perf_counter() - started,
        usage if usage is not None else "unavailable",
    )
    return ai_result