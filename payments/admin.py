from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'email', 'amount', 'status', 'reference', 'created_at')
    list_filter = ('status',)
    search_fields = ('email', 'reference')
    readonly_fields = ('id', 'created_at', 'updated_at')
