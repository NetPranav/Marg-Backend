from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import get_user_model

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Full user detail serializer (read-oriented)."""
    organization_name = serializers.CharField(
        source='organization.name', read_only=True, default=None
    )

    class Meta:
        model = User
        fields = (
            'id', 'email', 'first_name', 'last_name', 'phone_number',
            'role', 'organization', 'organization_name',
            'is_active', 'date_joined',
        )
        read_only_fields = ('id', 'email', 'date_joined')


class UserCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new users (admin action)."""
    password = serializers.CharField(
        write_only=True, required=True, style={'input_type': 'password'}, min_length=8
    )

    class Meta:
        model = User
        fields = (
            'email', 'password', 'first_name', 'last_name',
            'phone_number', 'role', 'organization',
        )

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating user profiles."""
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'phone_number', 'role', 'organization', 'is_active')
        extra_kwargs = {field: {'required': False} for field in fields}


class AuthUserSerializer(serializers.ModelSerializer):
    """Serializer for the /auth/me/ endpoint — includes org details."""
    organization_name = serializers.CharField(
        source='organization.name', read_only=True, default=None
    )

    class Meta:
        model = User
        fields = (
            'id', 'email', 'first_name', 'last_name', 'phone_number',
            'role', 'organization', 'organization_name',
            'is_active', 'is_staff', 'date_joined',
        )
        read_only_fields = fields


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Extends the default JWT login to include user role and
    organization info in the response body (not the token itself).
    """
    def validate(self, attrs):
        data = super().validate(attrs)
        user = self.user
        data['user'] = {
            'id': user.id,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'role': user.role,
            'organization': user.organization_id,
            'organization_name': user.organization.name if user.organization else None,
        }
        return data
