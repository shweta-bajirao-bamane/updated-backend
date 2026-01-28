from rest_framework import serializers

from accounts.models import User
from exam.models import Exam, UserExam



class ExamCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Exam
        fields = ("id", "name", "provider", "instructions", "exam_link", "is_active", "created_at")
        
class UserMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "first_name", "last_name", "email")
        
class UserExamCreateSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), write_only=True)
    exam = serializers.PrimaryKeyRelatedField(queryset=Exam.objects.all(), write_only=True)

    user_detail = UserMiniSerializer(source="user", read_only=True)
    exam_detail = ExamCreateSerializer(source="exam", read_only=True)

    class Meta:
        model = UserExam
        fields = (
            "id",
            "user",
            "exam",
            "status",
            "user_detail",
            "exam_detail",
        )

    def validate(self, data):
        if UserExam.objects.filter(
            user=data["user"], exam=data["exam"]
        ).exists():
            raise serializers.ValidationError(
                "Exam already assigned to this user"
            )
        return data
    
