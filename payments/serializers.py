from rest_framework import serializers
from .models import MomoPayment

class MomoPaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = MomoPayment
        fields = ['id', 'phone_number', 'amount']
        read_only_fields = ['id']