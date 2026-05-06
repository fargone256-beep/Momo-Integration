from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from .models import MomoPayment
from .serializers import MomoPaymentSerializer
from .client import request_to_pay, get_payment_status

"""Initialize the payment"""

class CreateMomoPaymentView(APIView):
    def post(self, request):
        serializer = MomoPaymentSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        payment = serializer.save(status='PENDING')

        try:
            reference_id = request_to_pay(
                amount=payment.amount,
                phone_number=payment.phone_number,
                external_id=payment.id,
                payer_message="Payment for order",
                payee_note="Thank You",
            )
        except Exception as e:
            payment.status = 'FAILED'
            payment.save()
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        payment.external_id = reference_id
        payment.save()

        return Response(
            {
                "payment_id": str(payment.id),
                "reference_id": reference_id,
                "status": payment.status,
                "message": "Payment initiated. Approve the MoMo prompt on your phone.",
            },
            status=status.HTTP_201_CREATED,
        )


class MomoPaymentStatusView(APIView):
    def get(self, request, pk):
        try:
            payment = MomoPayment.objects.get(pk=pk)
        except MomoPayment.DoesNotExist:
            return Response({"error": "Not found"}, status=status.HTTP_404_NOT_FOUND)

        if not payment.external_id:
            return Response(
                {
                    "payment_status": payment.status,
                    "message": "No external ID yet",
                }
            )

        try:
            status_data = get_payment_status(payment.external_id)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        momo_status = status_data.get("status")
        if momo_status == "SUCCESSFUL":
            payment.status = "SUCCESS"
        elif momo_status == "FAILED":
            payment.status = "FAILED"
        payment.save()

        return Response(
            {
                "payment_status": payment.status,
                "momo_status": momo_status,
                "raw": status_data,
            }
        )


@method_decorator(csrf_exempt, name='dispatch')
class MtnCallbackView(APIView):
    def post(self, request, *args, **kwargs):
        external_id = request.data.get("referenceId") or request.data.get("externalId")
        momo_status = request.data.get("status")

        if external_id:
            try:
                payment = MomoPayment.objects.get(external_id=external_id)
            except MomoPayment.DoesNotExist:
                payment = None

            if payment:
                if momo_status == "SUCCESSFUL":
                    payment.status = "SUCCESS"
                elif momo_status == "FAILED":
                    payment.status = "FAILED"
                payment.save()

        return Response({"detail": "OK"})