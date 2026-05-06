import uuid 
from django.db import models

class MomoPayment(models.Model):
    STATUS_CHOICES = (
    ('PENDING','Pending'),
    ('SUCCESS', 'Success'),
    ('FAILED', 'Failed'),
    )
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    phone_number = models.CharField(max_length=15)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    external_id = models.CharField(max_length=64, blank=True, null=True)
    payer_message = models.CharField(max_length=255, blank=True, null=True)
    payer_note = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.phone_number} - {self.amount} - {self.status}'