from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from .models import Payment
from .serializers import PaymentSerializer
from .client import initialize_transaction, verify_transaction, validate_webhook_signature


class InitializePaymentView(APIView):
    """
    Initialize a Paystack payment.
    Accepts: email, amount
    Returns: authorization_url for the customer to complete payment.
    """

    def post(self, request):
        serializer = PaymentSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        payment = serializer.save(status='PENDING')

        try:
            paystack_data = initialize_transaction(
                amount=payment.amount,
                email=payment.email,
            )
        except Exception as e:
            payment.status = 'FAILED'
            payment.save()
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        payment.reference = paystack_data.get("reference")
        payment.paystack_access_code = paystack_data.get("access_code")
        payment.authorization_url = paystack_data.get("authorization_url")
        payment.save()

        return Response(
            {
                "payment_id": str(payment.id),
                "reference": payment.reference,
                "authorization_url": payment.authorization_url,
                "status": payment.status,
                "message": "Payment initialized. Redirect the customer to the authorization URL.",
            },
            status=status.HTTP_201_CREATED,
        )


class VerifyPaymentView(APIView):
    """
    Verify a Paystack payment by its reference.
    """

    def get(self, request, reference):
        try:
            payment = Payment.objects.get(reference=reference)
        except Payment.DoesNotExist:
            return Response({"error": "Payment not found"}, status=status.HTTP_404_NOT_FOUND)

        try:
            paystack_data = verify_transaction(reference)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        paystack_status = paystack_data.get("status")
        if paystack_status == "success":
            payment.status = "SUCCESS"
        elif paystack_status in ("failed", "abandoned"):
            payment.status = "FAILED"
        payment.save()

        return Response(
            {
                "payment_id": str(payment.id),
                "payment_status": payment.status,
                "paystack_status": paystack_status,
                "raw": paystack_data,
            }
        )


@method_decorator(csrf_exempt, name='dispatch')
class PaystackWebhookView(APIView):
    """
    Webhook endpoint for Paystack event notifications.
    Paystack sends POST requests here when payment events occur.
    """

    def post(self, request, *args, **kwargs):
        # Verify the webhook signature
        signature = request.META.get("HTTP_X_PAYSTACK_SIGNATURE", "")
        if not validate_webhook_signature(request.body, signature):
            return Response({"error": "Invalid signature"}, status=status.HTTP_400_BAD_REQUEST)

        event = request.data.get("event")
        data = request.data.get("data", {})

        if event == "charge.success":
            reference = data.get("reference")
            if reference:
                try:
                    payment = Payment.objects.get(reference=reference)
                    payment.status = "SUCCESS"
                    payment.save()
                except Payment.DoesNotExist:
                    pass

        return Response({"detail": "OK"}, status=status.HTTP_200_OK)