# payments/client.py
import hmac
import hashlib
import requests
from django.conf import settings

BASE_URL = "https://api.paystack.co"


def _get_headers():
    """
    Returns the standard Paystack authorization headers.
    """
    return {
        "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}",
        "Content-Type": "application/json",
    }


def initialize_transaction(amount, email, reference=None, callback_url=None):
    """
    Initialize a Paystack transaction.
    Amount should be in the major currency unit (e.g. Naira).
    It will be converted to the minor unit (kobo) automatically.
    Returns the full Paystack response data including authorization_url.
    """
    url = f"{BASE_URL}/transaction/initialize"

    # Paystack expects amount in kobo (minor unit)
    amount_in_kobo = int(amount * 100)

    payload = {
        "email": email,
        "amount": str(amount_in_kobo),
    }

    if reference:
        payload["reference"] = reference

    if callback_url:
        payload["callback_url"] = callback_url

    response = requests.post(url, headers=_get_headers(), json=payload)
    response.raise_for_status()
    data = response.json()

    if not data.get("status"):
        raise Exception(data.get("message", "Failed to initialize transaction"))

    return data["data"]


def verify_transaction(reference):
    """
    Verify a Paystack transaction by its reference.
    Returns the full transaction data from Paystack.
    """
    url = f"{BASE_URL}/transaction/verify/{reference}"

    response = requests.get(url, headers=_get_headers())
    response.raise_for_status()
    data = response.json()

    if not data.get("status"):
        raise Exception(data.get("message", "Failed to verify transaction"))

    return data["data"]


def validate_webhook_signature(payload_body: bytes, signature: str) -> bool:
    """
    Validate that a webhook request actually came from Paystack
    by comparing the x-paystack-signature header against an HMAC
    hash of the request body using your secret key.
    """
    expected = hmac.new(
        settings.PAYSTACK_SECRET_KEY.encode("utf-8"),
        payload_body,
        hashlib.sha512,
    ).hexdigest()
    return hmac.compare_digest(expected, signature)