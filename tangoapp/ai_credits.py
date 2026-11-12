import json
import logging
import os
import threading
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

from azure.core import MatchConditions
from azure.core.exceptions import ResourceExistsError, ResourceModifiedError, ResourceNotFoundError
from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobClient

logger = logging.getLogger(__name__)

DAILY_CREDIT_ALLOCATION = Decimal("10000")
LOCAL_FILE = Path(__file__).resolve().parent / "ai_credits.json"
BLOB_NAME = "ai_credits.json"
STORAGE_ACCOUNT_URL = os.getenv("AZURE_STORAGE_ACCOUNT_URL")
STORAGE_CONTAINER_NAME = os.getenv("AZURE_STORAGE_CONTAINER_NAME")
_STORAGE_CREDENTIAL = (
    DefaultAzureCredential()
    if STORAGE_ACCOUNT_URL and STORAGE_CONTAINER_NAME
    else None
)
_LOCAL_LOCK = threading.Lock()


def _today_utc():
    return datetime.now(timezone.utc).date().isoformat()


def _new_state(day=None):
    return {
        "date": day or _today_utc(),
        "remaining": float(DAILY_CREDIT_ALLOCATION),
        "tracked": True,
    }


def _normalize_state(value):
    if not isinstance(value, dict):
        return _new_state()
    try:
        remaining = Decimal(str(value.get("remaining", DAILY_CREDIT_ALLOCATION)))
        if not remaining.is_finite():
            raise InvalidOperation
    except (InvalidOperation, TypeError, ValueError):
        remaining = DAILY_CREDIT_ALLOCATION
    return {
        "date": str(value.get("date", "")),
        "remaining": float(max(Decimal("0"), min(DAILY_CREDIT_ALLOCATION, remaining))),
        "tracked": bool(value.get("tracked", True)),
    }


def _local_read():
    try:
        return _normalize_state(json.loads(LOCAL_FILE.read_text(encoding="utf-8")))
    except FileNotFoundError:
        return _new_state()
    except (OSError, ValueError, json.JSONDecodeError):
        logger.exception("Could not read ai_credits.json; starting today's balance")
        return _new_state()


def _local_write(state):
    temporary = LOCAL_FILE.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(state, indent=2), encoding="utf-8")
    temporary.replace(LOCAL_FILE)


def _blob_client():
    return BlobClient(
        account_url=STORAGE_ACCOUNT_URL,
        container_name=STORAGE_CONTAINER_NAME,
        blob_name=BLOB_NAME,
        credential=_STORAGE_CREDENTIAL,
    )


def _get_local_state():
    with _LOCAL_LOCK:
        state = _local_read()
        if state["date"] != _today_utc():
            state = _new_state()
            _local_write(state)
        elif not LOCAL_FILE.exists():
            _local_write(state)
        return state


def _update_local_state(usage=None):
    with _LOCAL_LOCK:
        state = _local_read()
        if state["date"] != _today_utc():
            state = _new_state()
        if usage is None:
            state["tracked"] = False
        else:
            state["remaining"] = float(max(Decimal("0"), Decimal(str(state["remaining"])) - usage))
        _local_write(state)
        return state


def _read_blob_state(blob):
    try:
        downloader = blob.download_blob()
        raw = json.loads(downloader.readall())
        return _normalize_state(raw), downloader.properties.etag
    except ResourceNotFoundError:
        return None, None


def _get_blob_state(blob):
    for _ in range(5):
        state, etag = _read_blob_state(blob)
        if state is None:
            initial = _new_state()
            try:
                blob.upload_blob(json.dumps(initial), overwrite=False, content_type="application/json")
                return initial
            except ResourceExistsError:
                continue
        if state["date"] == _today_utc():
            return state
        fresh = _new_state()
        try:
            blob.upload_blob(
                json.dumps(fresh), overwrite=True, etag=etag,
                match_condition=MatchConditions.IfNotModified,
                content_type="application/json",
            )
            return fresh
        except ResourceModifiedError:
            continue
    raise RuntimeError("Could not reset the daily AI credit balance due to concurrent updates.")


def _update_blob_state(blob, usage):
    for _ in range(10):
        state, etag = _read_blob_state(blob)
        if state is None or state["date"] != _today_utc():
            state = _new_state()
            if etag is None:
                try:
                    blob.upload_blob(json.dumps(state), overwrite=False, content_type="application/json")
                    continue
                except ResourceExistsError:
                    continue
        remaining = max(Decimal("0"), Decimal(str(state["remaining"])) - usage)
        updated = {
            "date": _today_utc(),
            "remaining": float(remaining),
            "tracked": bool(state.get("tracked", True)),
        }
        try:
            if etag is None:
                blob.upload_blob(json.dumps(updated), overwrite=False, content_type="application/json")
            else:
                blob.upload_blob(
                    json.dumps(updated), overwrite=True, etag=etag,
                    match_condition=MatchConditions.IfNotModified,
                    content_type="application/json",
                )
            return updated
        except (ResourceModifiedError, ResourceExistsError):
            continue
    raise RuntimeError("Could not update AI credits after repeated concurrent changes.")


def _mark_blob_untracked(blob):
    for _ in range(10):
        state, etag = _read_blob_state(blob)
        if state is None or state["date"] != _today_utc():
            state = _new_state()
        updated = {
            "date": _today_utc(),
            "remaining": state["remaining"],
            "tracked": False,
        }
        try:
            if etag is None:
                blob.upload_blob(json.dumps(updated), overwrite=False, content_type="application/json")
            else:
                blob.upload_blob(
                    json.dumps(updated), overwrite=True, etag=etag,
                    match_condition=MatchConditions.IfNotModified,
                    content_type="application/json",
                )
            return updated
        except (ResourceModifiedError, ResourceExistsError):
            continue
    raise RuntimeError("Could not mark AI credit tracking as incomplete after concurrent updates.")


def get_credit_balance():
    """Return today's remaining Tango credits, resetting lazily at UTC midnight."""
    if _STORAGE_CREDENTIAL is None:
        return _get_local_state()
    blob = _blob_client()
    try:
        return _get_blob_state(blob)
    finally:
        blob.close()


def record_ai_usage(raw_usage):
    """Subtract provider-reported usage after a successful inference response.

    If Cloudflare does not return a usage figure, leave the balance unchanged
    rather than guessing the cost of the request.
    """
    if raw_usage is None:
        logger.warning("Cloudflare did not report inference usage; marking today's credit balance as incomplete")
        if _STORAGE_CREDENTIAL is None:
            return _update_local_state(None)
        blob = _blob_client()
        try:
            return _mark_blob_untracked(blob)
        finally:
            blob.close()
    try:
        usage = Decimal(str(raw_usage))
        if not usage.is_finite() or usage < 0:
            raise InvalidOperation
    except (InvalidOperation, TypeError, ValueError):
        logger.warning("Ignoring invalid Cloudflare AI usage value: %r", raw_usage)
        return None
    if usage == 0:
        return get_credit_balance()

    if _STORAGE_CREDENTIAL is None:
        return _update_local_state(usage)
    blob = _blob_client()
    try:
        return _update_blob_state(blob, usage)
    finally:
        blob.close()