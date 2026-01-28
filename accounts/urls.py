from django.urls import path

from accounts.views import AdminStaffRegisterAPIView, AdminUserListAPIView, ForgotPasswordAPIView, LoginAPIView, LogoutAPIView, ProfileUpdateAPIView,  ResetPasswordAPIView, StudentListAPIView, VerifyOTPAPIView

urlpatterns = [
    path('register/', AdminStaffRegisterAPIView.as_view(), name='register'),
    path('login/', LoginAPIView.as_view(), name='login'),
    path('forgot-password/', ForgotPasswordAPIView.as_view(), name='forgot-password'),
    path('verify-otp/', VerifyOTPAPIView.as_view(), name='verify-otp') , 
    path('reset-password/', ResetPasswordAPIView.as_view(), name='reset-password'),  
    path('profile/', ProfileUpdateAPIView.as_view(), name='profile'), 
    path('logout/', LogoutAPIView.as_view(), name='logout'),
    
    path("admin-users/", AdminUserListAPIView.as_view(), name="admin-users"),
    path("only-students/", StudentListAPIView.as_view(), name="only-students")
    
    
]