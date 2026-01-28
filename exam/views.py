from datetime import timezone
from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.authentication import (TokenAuthentication)

from accounts.models import User
from accounts.permissions import IsAdmin, IsCounsellor, IsSuperAdmin
from exam.serializers import ExamCreateSerializer, UserExamCreateSerializer
from rest_framework.response import Response
from rest_framework import status
from django.utils.timezone import now

class ExamCreateAPIView(APIView):
    """
    Admin API to add new exam
    """
    permission_classes = [ IsSuperAdmin]

    def post(self, request):
        serializer = ExamCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        exam = serializer.save()

        return Response(
            {
                "success": True,
                "message": "Exam created successfully",
                "data": {
                    "id": exam.id,
                    "name": exam.name,
                    "provider": exam.provider,
                    "exam_link": exam.exam_link,
                    "is_active": exam.is_active,
                },
            },
            status=status.HTTP_201_CREATED,
        )
        
class UserExamCreateAPIView(APIView):
    """
    Assign exam to user / create user_exam entry
    """
    permission_classes = [IsSuperAdmin | IsAdmin | IsCounsellor]

    def post(self, request):
        serializer = UserExamCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user_exam = serializer.save()

        if user_exam.status == "completed":
            user_exam.completed_at = timezone.now()
            user_exam.approved_by = request.user
            user_exam.save()

        return Response(
            {
                "success": True,
                "message": "Exam assigned to user successfully",
                "data": serializer.data,
            },
            status=status.HTTP_201_CREATED,
        )
        
