from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from accounts.models import User
from accounts.permissions import IsAdmin, IsCounsellor, IsLeadCounsellor, IsSuperAdmin
from counselling_slot.serializers import CounsellorSerializer, LeadCounsellorSerializer

class LeadCounsellorOnlyAPIView(APIView):
    # permission_classes = [IsAuthenticated, IsLeadCounsellor]
    permission_classes = [IsAdmin | IsSuperAdmin | IsLeadCounsellor | IsCounsellor ]

    def get(self, request):
        lead_counsellors = User.objects.filter(
            role__name="lead_counsellor",
            is_active=True
        )

        serializer = LeadCounsellorSerializer(lead_counsellors, many=True)
        return Response({
            "count": lead_counsellors.count(),
            "data": serializer.data
        })

class CounsellorListAPIView(APIView):
    # permission_classes = [IsAuthenticated]
    permission_classes = [IsAdmin | IsSuperAdmin | IsLeadCounsellor | IsCounsellor ]

    def get(self, request):
        counsellors = User.objects.filter(
            role__name="counsellor",
            is_active=True
        )

        serializer = CounsellorSerializer(counsellors, many=True)
        return Response({
            "count": counsellors.count(),
            "data": serializer.data
        })