from django.urls import path

from counselling_slot.views import CounsellorListAPIView, LeadCounsellorOnlyAPIView


urlpatterns = [
    path("lead-counsellor/", LeadCounsellorOnlyAPIView.as_view()),
    path("counsellor/", CounsellorListAPIView.as_view()),
]