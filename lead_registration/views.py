import random
import string
from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import status
from django.db import IntegrityError, transaction
import logging

from accounts.models import Role, User
from accounts.permissions import IsAdmin, IsSuperAdmin
from accounts.services.whatsapp_service import send_whatsapp_otp
from accounts.utils import generate_otp, generate_password, generate_role_id, send_credentials_email
from exam.models import UserExam
from lead_registration.models import Lead, ParentProfile, StudentProfile
from lead_registration.serializers import AddUserSerializer, LeadSerializer, UserProgramPackageResponseSerializer
from payment.models import Payment, PaymentLog
from program_package.models import UserProgramPackage
from report.models import Report


logger = logging.getLogger('lead_registration')

class StudentRegisterAPIView(APIView):
    permission_classes = [AllowAny]

    @transaction.atomic
    def post(self, request):
        data = request.data

        email = data.get("email")
        password = data.get("password")

        # -----------------------------
        # 1. REQUIRED VALIDATION
        # -----------------------------
        if not email or not password:
            return Response(
                {"error": "Email and password are required"},
                status=400
            )

        if User.objects.filter(email=email).exists():
            return Response(
                {"error": "Email already registered"},
                status=400
            )

        # -----------------------------
        # 2. GET STUDENT ROLE
        # -----------------------------
        try:
            student_role = Role.objects.get(name="student")
        except Role.DoesNotExist:
            return Response(
                {"error": "Student role not configured"},
                status=500
            )

        # -----------------------------
        # 3. GENERATE STUDENT USER ID
        # -----------------------------
        student_public_id = generate_role_id(
            "student",
            User,
            "public_id"
        )

        # -----------------------------
        # 4. CREATE USER
        # -----------------------------
        user = User.objects.create_user(
            email=email,
            password=password,
            role=student_role,
            public_id=student_public_id,  # 👈 AUTO ID
            first_name=data.get("first_name"),
            last_name=data.get("last_name"),
            phone=data.get("phone"),
            is_active=True
        )

        # -----------------------------
        # 5. CREATE STUDENT PROFILE
        # -----------------------------
        StudentProfile.objects.create(
            user=user,
            parent_id=data.get("parent_id"),
            study_class=data.get("study_class"),
            current_academic_stage=data.get("current_academic_stage"),
            current_academic_year=data.get("current_academic_year"),
            school_college=data.get("school_college"),
            city=data.get("city")
        )

        return Response({
            "message": "Student registered successfully",
            "student_id": user.public_id,
            "email": user.email
        }, status=201)



class ParentSendOTPAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        phone = request.data.get("phone")

        if not phone:
            return Response(
                {"error": "Phone number is required"},
                status=400
            )

        # -----------------------------
        # 1. GET PARENT ROLE (SAFE)
        # -----------------------------
        parent_role = Role.objects.filter(name="parent").first()
        if not parent_role:
            return Response(
                {"error": "Parent role not configured"},
                status=500
            )

        try:
            # -----------------------------
            # 2. FIND OR CREATE USER
            # -----------------------------
            parent_user = User.objects.filter(
                phone=phone,
                role=parent_role
            ).first()

            if not parent_user:
                # ✅ Extra safety check
                if User.objects.filter(phone=phone).exists():
                    return Response(
                        {"error": "Phone number already registered"},
                        status=400
                    )

                parent_user = User.objects.create(
                    phone=phone,
                    role=parent_role,
                    is_active=False
                )

            # -----------------------------
            # 3. FIND OR CREATE PROFILE
            # -----------------------------
            parent_profile, _ = ParentProfile.objects.get_or_create(
                user=parent_user
            )

            # -----------------------------
            # 4. GENERATE & SAVE OTP
            # -----------------------------
            otp = generate_otp()
            parent_profile.set_otp(otp)

            # -----------------------------
            # 5. SEND OTP
            # -----------------------------
            send_whatsapp_otp(phone, otp)

            return Response({
                "message": "OTP sent successfully on WhatsApp",
                "phone": phone
            }, status=200)

        except IntegrityError:
            return Response(
                {"error": "Phone number already exists"},
                status=400
            )
    
        
class ParentVerifyOTPAPIView(APIView):
    permission_classes = [AllowAny]

    @transaction.atomic
    def post(self, request):
        data = request.data

        phone = data.get("phone")
        otp = data.get("otp")

        if not phone or not otp:
            return Response(
                {"error": "Phone and OTP are required"},
                status=400
            )

        parent_profile = ParentProfile.objects.filter(
            user__phone=phone
        ).select_related("user").first()

        if not parent_profile:
            return Response(
                {"error": "Parent not found"},
                status=404
            )

        # -----------------------------
        # 1. VERIFY OTP
        # -----------------------------
        if not parent_profile.verify_otp(otp):
            return Response(
                {"error": "Invalid or expired OTP"},
                status=400
            )

        user = parent_profile.user

        # -----------------------------
        # 2. SAVE USER DATA (OPTIONAL)
        # -----------------------------
        user.first_name = data.get("first_name", user.first_name)
        user.last_name = data.get("last_name", user.last_name)
        user.email = data.get("email", user.email)

        password = data.get("password")
        if password:
            user.set_password(password)

        # -----------------------------
        # 3. GENERATE PARENT ID
        # -----------------------------
        if not user.public_id:
            user.public_id = generate_role_id(
                "parent",
                User,
                "public_id"
            )

        user.is_active = True
        user.save()

        # -----------------------------
        # 4. SAVE PARENT PROFILE DATA
        # -----------------------------
        parent_profile.profession = data.get(
            "profession",
            parent_profile.profession
        )
        parent_profile.organization_name = data.get(
            "organization_name",
            parent_profile.organization_name
        )
        parent_profile.education_level = data.get(
            "education_level",
            parent_profile.education_level
        )
        parent_profile.background = data.get(
            "background",
            parent_profile.background
        )
        parent_profile.annual_income_range = data.get(
            "annual_income_range",
            parent_profile.annual_income_range
        )
        parent_profile.expectations_from_student = data.get(
            "expectations_from_student",
            parent_profile.expectations_from_student
        )

        parent_profile.save()

        return Response({
            "message": "OTP verified successfully. Parent registered successfully.",
            "parent_id": user.public_id,
            "phone": user.phone,
            "email": user.email
        }, status=200)
        

class AddEnquiryAPIView(APIView):
    """
    API to create a new enquiry (POST) and update an existing enquiry (PUT).
    """
    permission_classes = [IsSuperAdmin | IsAdmin]

    def post(self, request):
        try:
            serializer = LeadSerializer(data=request.data)

            if serializer.is_valid():
                lead = serializer.save()

                logger.info(
                    f"New enquiry created | Lead ID: {lead.id} | "
                    f"Name: {lead.first_name} {lead.last_name}"
                )

                return Response(
                    {
                        "message": "Enquiry created successfully",
                        "data": serializer.data
                    },
                    status=status.HTTP_201_CREATED
                )

            logger.warning(
                f"Enquiry validation failed | Errors: {serializer.errors}"
            )

            return Response(
                {
                    "message": "Validation error",
                    "errors": serializer.errors
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        except Exception as e:
            logger.error(f"Enquiry creation failed | Error: {str(e)}")

            return Response(
                {
                    "message": "Something went wrong while creating enquiry",
                    "error": str(e)
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )  
            
    def put(self, request, pk):
        """
        API to update an existing enquiry using lead ID.
        """
        try:
            try:
                lead = Lead.objects.get(pk=pk)
            except Lead.DoesNotExist:
                return Response(
                    {"message": "Enquiry not found"},
                    status=status.HTTP_404_NOT_FOUND
                )

            serializer = LeadSerializer(lead, data=request.data)

            if serializer.is_valid():
                lead = serializer.save()

                logger.info(
                    f"Enquiry updated | Lead ID: {lead.id} | "
                    f"Updated by user: {request.user}"
                )

                return Response(
                    {
                        "message": "Enquiry updated successfully",
                        "data": serializer.data
                    },
                    status=status.HTTP_200_OK
                )

            logger.warning(
                f"Enquiry update validation failed | Lead ID: {pk} | "
                f"Errors: {serializer.errors}"
            )

            return Response(
                {
                    "message": "Validation error",
                    "errors": serializer.errors
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        except Exception as e:
            logger.error(
                f"Enquiry update failed | Lead ID: {pk} | Error: {str(e)}"
            )

            return Response(
                {
                    "message": "Something went wrong while updating enquiry",
                    "error": str(e)
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            
  
class LeadListAPIView(APIView):
    """
    API to fetch all leads for lead table.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            leads = Lead.objects.select_related('program').order_by('-created_at')

            serializer = LeadSerializer(leads, many=True)

            logger.info(f"Leads fetched successfully | Count: {leads.count()}")

            return Response(
                {
                    "message": "Leads fetched successfully",
                    "count": leads.count(),
                    "data": serializer.data
                },
                status=status.HTTP_200_OK
            )

        except Exception as e:
            logger.error(f"Failed to fetch leads | Error: {str(e)}")

            return Response(
                {
                    "message": "Something went wrong while fetching leads",
                    "error": str(e)
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            
            
class AddUserAPIView(APIView):
    permission_classes = [IsAdmin | IsSuperAdmin]

    def post(self, request):
        serializer = AddUserSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                {
                    "message": "Validation error",
                    "errors": serializer.errors
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            with transaction.atomic():
                # 1️⃣ Get student role
                student_role = Role.objects.get(name="student")

                # 2️⃣ Generate random password using existing function
                password = generate_password()

                # 3️⃣ Create User
                user = User.objects.create(
                    first_name=serializer.validated_data["first_name"],
                    last_name=serializer.validated_data["last_name"],
                    email=serializer.validated_data["email"],
                    phone=serializer.validated_data["phone"],
                    role=student_role,
                    is_active=True
                )
                user.set_password(password)
                user.save()

                # 4️⃣ Create StudentProfile
                StudentProfile.objects.create(
                    user=user,
                    study_class=serializer.validated_data.get("study_class"),
                    current_academic_stage=serializer.validated_data.get("current_academic_stage"),
                    current_academic_year=serializer.validated_data.get("current_academic_year"),
                    school_college=serializer.validated_data.get("school_college"),
                    city=serializer.validated_data.get("city"),
                )

                # 5️⃣ Assign Program & Package
                upp = UserProgramPackage.objects.create(
                    user=user,
                    program=serializer.validated_data["program"],
                    package=serializer.validated_data["package"],
                    assigned_by=request.user.email
                )

                # 6️⃣ Send email with credentials
                try:
                    send_credentials_email(user.email, password)
                except Exception as e:
                    print("Email sending failed:", e)  # Optional: log error

                response_data = UserProgramPackageResponseSerializer(upp).data

                return Response(
                    {
                        "message": "Student created successfully and credentials sent via email",
                        "data": {
                            "id": user.id,
                            "first_name": user.first_name,
                            "last_name": user.last_name,
                            "email": user.email,
                            "phone": user.phone,
                            "program": response_data["program"],
                            "package": response_data["package"]
                        }
                    },
                    status=status.HTTP_201_CREATED
                )

        except Exception as e:
            return Response(
                {
                    "message": "Something went wrong while adding student",
                    "error": str(e)
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            
            
class AdminUserFullUpdateAPIView(APIView):
    """
    ONE API to update:
    Payment + Program + Package + Exam + Report
    """

    def put(self, request, user_id):
        data = request.data

        with transaction.atomic():

            # ============================
            # 1️⃣ PAYMENT
            # ============================
            payment_data = data.get("payment")
            if payment_data:
                payment = Payment.objects.select_for_update().get(
                    id=payment_data["payment_id"],
                    user_id=user_id
                )

                old_status = payment.status

                for field in [
                    "status", "amount"
                    # "method",
                    # "payment_type", "transaction_id", "proof_file"
                ]:
                    if field in payment_data:
                        setattr(payment, field, payment_data[field])

                payment.verified_by = request.user
                payment.save()

                PaymentLog.objects.create(
                    payment=payment,
                    old_status=old_status,
                    new_status=payment.status,
                    changed_by=request.user,
                )

            # ============================
            # 2️⃣ PROGRAM + PACKAGE
            # ============================
            # program_data = data.get("program_package")
            # if program_data:
            #     UserProgramPackage.objects.filter(
            #         user_id=user_id
            #     ).delete()

            #     UserProgramPackage.objects.create(
            #         user_id=user_id,
            #         program_id=program_data["program_id"],
            #         package_id=program_data["package_id"],
            #         assigned_by="admin"
            #     )

            # ============================
            # 3️⃣ EXAM
            # ============================
            exam_data = data.get("exam")
            if exam_data:
                UserExam.objects.filter(
                    user_id=user_id,
                    exam_id=exam_data["exam_id"]
                ).update(
                    status=exam_data["status"],
                    approved_by=request.user
                )

            # ============================
            # 4️⃣ REPORT
            # ============================
            report_data = data.get("report")
            if report_data and "is_locked" in report_data:
                Report.objects.filter(user_id=user_id).update(
                    is_locked=report_data["is_locked"]
                )

            # ============================
            # 5️⃣ AUTO RULES
            # ============================
            if payment_data and payment.status == "fully_paid":
                UserExam.objects.filter(user_id=user_id).update(status="completed")
                Report.objects.filter(user_id=user_id).update(is_locked=False)

            if payment_data and payment.status in ["partial_paid", "verification_pending"]:
                Report.objects.filter(user_id=user_id).update(is_locked=True)

        return Response(
            {
                "success": True,
                "message": "User journey updated successfully"
            },
            status=status.HTTP_200_OK,
        )
