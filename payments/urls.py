from django.urls import path
from .views import CreateMomoPaymentView, MomoPaymentStatusView, MtnCallbackView

urlpatterns = [
    path('momo/create/', CreateMomoPaymentView.as_view(), name='momo-create'),
    path('momo/<uuid:pk>/status/', MomoPaymentStatusView.as_view(), name='momo-status'),
    path('mtn-callback/', MtnCallbackView.as_view(), name='mtn-callback'),
]