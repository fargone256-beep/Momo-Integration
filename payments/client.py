# payments/client.py
import uuid
import requests
from django.conf import settings

BASE_URL = "https://sandbox.momodeveloper.mtn.com"


def get_access_token():
    """
    Uses API User ID + API Key + subscription key to get an access token.
    """
    url = f"{BASE_URL}/collection/token/"
    headers = {
        "Ocp-Apim-Subscription-Key": settings.MTN_MOMO_SUBSCRIPTION_KEY,
    }
    auth = (settings.MTN_MOMO_API_USER_ID, settings.MTN_MOMO_API_KEY)

    response = requests.post(url, headers=headers, auth=auth)
    response.raise_for_status()
    data = response.json()
    return data["access_token"]


def request_to_pay(amount, phone_number, external_id, payer_message="", payee_note=""):
    """
    Sends a 'request to pay' to MoMo (this triggers the prompt).
    """
    token = get_access_token()
    reference_id = str(uuid.uuid4())

    url = f"{BASE_URL}/collection/v1_0/requesttopay"
    headers = {
        "Authorization": f"Bearer {token}",
        "X-Reference-Id": reference_id,
        "X-Target-Environment": settings.MTN_MOMO_TARGET_ENVIRONMENT,
        "Ocp-Apim-Subscription-Key": settings.MTN_MOMO_SUBSCRIPTION_KEY,
        "Content-Type": "application/json",
    }
    payload = {
        "amount": str(amount),
        "currency": "EUR",  # MTN sandbox default currency; live might be different
        "externalId": str(external_id),
        "payer": {
            "partyIdType": "MSISDN",
            "partyId": phone_number,
        },
        "payerMessage": payer_message or "Payment for order",
        "payeeNote": payee_note or "Thank you",
    }

    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()
    return reference_id


def get_payment_status(reference_id):
    """
    Check the status of a requestToPay using the reference ID.
    """
    token = get_access_token()
    url = f"{BASE_URL}/collection/v1_0/requesttopay/{reference_id}"
    headers = {
        "Authorization": f"Bearer {token}",
        "X-Target-Environment": settings.MTN_MOMO_TARGET_ENVIRONMENT,
        "Ocp-Apim-Subscription-Key": settings.MTN_MOMO_SUBSCRIPTION_KEY,
    }
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.json()