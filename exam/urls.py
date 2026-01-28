from django.urls import path

from exam.views import ExamCreateAPIView, UserExamCreateAPIView


urlpatterns = [
    path("add-exams/", ExamCreateAPIView.as_view(), name="exam-create"),
    path("assign-exam/",UserExamCreateAPIView.as_view(), name="assign-exam-to-user")
    
    
]