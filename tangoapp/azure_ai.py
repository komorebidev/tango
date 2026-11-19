import logging
import os
import requests
from azure.identity import DefaultAzureCredential
logger = logging.getLogger(__name__)
AZURE_AI_API_VERSION = "2024-10-21"

def run_azure_ai(messages: list[dict]) -> dict:
    """Return an Azure OpenAI chat-completions response matching Cloudflare's shape."""
    endpoint = os.getenv("AZURE_AI_ENDPOINT", "").rstrip("/")
    deployment = os.getenv("AZURE_AI_DEPLOYMENT", "")
    if not endpoint or not deployment:
        raise RuntimeError("Azure AI endpoint or deployment is not configured.")
    credential = DefaultAzureCredential()
    token = credential.get_token("https://cognitiveservices.azure.com/.default").token
    url = f"{endpoint}/openai/deployments/{deployment}/chat/completions"
    try:
        response = requests.post(
            url,
            params={"api-version": AZURE_AI_API_VERSION},
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            json={"messages": messages, "max_completion_tokens": 1000},
            timeout=(20, 60),
        )
        response.raise_for_status()
        result = response.json()
    except requests.RequestException:
        logger.exception("[azure-ai] inference request failed")
        raise
    if not result.get("choices"):
        raise RuntimeError("Azure AI returned no choices.")
    logger.info("[azure-ai] request_succeeded deployment=%s", deployment)
    return result
