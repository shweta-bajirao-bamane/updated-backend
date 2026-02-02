from django.urls import path
from lead_registration.views import (
    AddEnquiryAPIView,
    AddUserAPIView,
    AdminUserFullUpdateAPIView,
    ConvertLeadAPIView,
    LeadListAPIView,
    ParentSendOTPAPIView,
    ParentVerifyOTPAPIView,
    StudentRegisterAPIView
)

urlpatterns = [
    path('student-registration/', StudentRegisterAPIView.as_view(), name='student-registration'),
    path('send-otp/', ParentSendOTPAPIView.as_view(), name='parent-otp'),
    path('verify-otp-register/', ParentVerifyOTPAPIView.as_view(), name='parent-register-otp-verify'),
    
    path('add-enquiry/', AddEnquiryAPIView.as_view(), name='add-enquiry'),
    path('leads/', AddEnquiryAPIView.as_view(), name='delete-lead'),
    path("all-leads/", LeadListAPIView.as_view(), name="lead-list"), 
    path('leads/<int:pk>/', AddEnquiryAPIView.as_view(), name='update-enquiry'),
    
    path('add-users/', AddUserAPIView.as_view(), name='add-users'),
    path('add-users/<int:id>/', AddUserAPIView.as_view(), name='add-users'),
    path('update-user/<int:user_id>/', AdminUserFullUpdateAPIView.as_view(), name="update-user"),
    
    path("leads/<int:lead_id>/convert/", ConvertLeadAPIView.as_view(), name="convert-to-user"),
]
