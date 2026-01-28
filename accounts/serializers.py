from rest_framework import serializers

from accounts.models import Role, User

class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ['id', 'name']  # include other fields if needed

class UserSerializer(serializers.ModelSerializer):
    role = RoleSerializer(read_only=True)  # nested role info

    class Meta:
        model = User
        fields = [
            'id',
            'public_id',
            'first_name',
            'last_name',
            'email',
            'phone',
            'role',
            'is_active',
            'is_staff',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'public_id', 'created_at', 'updated_at']