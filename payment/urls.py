from django.urls import path

from payment.views import PaymentCreateAPIView, PaymentListAPIView, PaymentUpdateAPIView, VerifyPaymentAPIView


urlpatterns = [
    path("payments/", PaymentCreateAPIView.as_view(), name="payment-create"),
    path("update-payments/<int:pk>/", PaymentCreateAPIView.as_view()),
    path("payments/<int:payment_id>/", PaymentUpdateAPIView.as_view(), name="payment-update"),
    path("verify-payment/<int:payment_id>/", VerifyPaymentAPIView.as_view(), name="verify-payment"),
    path('list-payments/', PaymentListAPIView.as_view(), name='payment-list'),
]
