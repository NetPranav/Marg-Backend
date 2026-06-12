from rest_framework import viewsets, generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from drf_spectacular.utils import extend_schema, extend_schema_view

from common.enums import UserRole
from common.permissions import IsSuperAdmin
from .serializers import (
    UserSerializer,
    UserCreateSerializer,
    UserUpdateSerializer,
    AuthUserSerializer,
    CustomTokenObtainPairSerializer,
)

User = get_user_model()


# ─── Auth Views ──────────────────────────────────────────────────────────────

@extend_schema(tags=['Authentication'])
class CustomTokenObtainPairView(TokenObtainPairView):
    """Login endpoint — returns JWT tokens plus user role & org info."""
    serializer_class = CustomTokenObtainPairSerializer


@extend_schema(tags=['Authentication'])
class LogoutView(APIView):
    """Blacklist the refresh token to log the user out."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if not refresh_token:
                return Response(
                    {"success": False, "message": "Refresh token is required."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response(
                {"success": True, "message": "Logged out successfully."},
                status=status.HTTP_200_OK,
            )
        except Exception:
            return Response(
                {"success": False, "message": "Invalid or expired token."},
                status=status.HTTP_400_BAD_REQUEST,
            )


@extend_schema(tags=['Authentication'])
class MeView(generics.RetrieveAPIView):
    """Returns the currently authenticated user's profile."""
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = AuthUserSerializer

    def get_object(self):
        return self.request.user

    def retrieve(self, request, *args, **kwargs):
        serializer = self.get_serializer(self.get_object())
        return Response({"success": True, "data": serializer.data})


# ─── User Management Views ──────────────────────────────────────────────────

@extend_schema_view(
    list=extend_schema(tags=['Users'], summary='List users'),
    create=extend_schema(tags=['Users'], summary='Create a user'),
    retrieve=extend_schema(tags=['Users'], summary='Get user detail'),
    partial_update=extend_schema(tags=['Users'], summary='Update a user'),
    destroy=extend_schema(tags=['Users'], summary='Delete a user'),
)
class UserViewSet(viewsets.ModelViewSet):
    """
    User management.

    - Super Admin: full CRUD on all users.
    - Org managers: read-only access to users in their own organization.
    """
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_permissions(self):
        if self.action in ('create', 'destroy'):
            return [IsSuperAdmin()]
        return [permissions.IsAuthenticated()]

    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        if self.action == 'partial_update':
            return UserUpdateSerializer
        return UserSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role == UserRole.SUPER_ADMIN:
            return User.objects.select_related('organization').all()
        # Non-admins see only their own org's users
        return User.objects.select_related('organization').filter(
            organization=user.organization
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {
                "success": True,
                "message": "User created successfully.",
                "data": UserSerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_active = False
        instance.save(update_fields=['is_active'])
        return Response(
            {"success": True, "message": "User deactivated successfully."},
            status=status.HTTP_200_OK,
        )
