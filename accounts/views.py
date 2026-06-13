from django.db import transaction
from rest_framework import viewsets, generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from drf_spectacular.utils import extend_schema, extend_schema_view
from organizations.models import Organization
from common.enums import OrganizationType, WarehouseType, UserRole
from warehouses.models import Warehouse, Rack, Shelf, DockBay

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


@extend_schema(tags=['Authentication'])
class WarehouseRegistrationView(APIView):
    """
    Handles the 5-step warehouse onboarding in a single atomic transaction.
    Creates Organization, Warehouse, Manager User, and Initial Layout.
    """
    permission_classes = [permissions.AllowAny]

    @transaction.atomic
    def post(self, request):
        data = request.data
        
        # 1. Organization Info
        org_name = data.get('company_name') or data.get('warehouse_name', 'New Warehouse')
        email = data.get('email', '')
        phone = data.get('phone_number', '')
        password = data.get('password')

        if not email or not password:
            return Response({"success": False, "message": "Email and password are required."}, status=status.HTTP_400_BAD_REQUEST)
        
        if User.objects.filter(email=email).exists():
            return Response({"success": False, "message": "User with this email already exists."}, status=status.HTTP_400_BAD_REQUEST)

        org = Organization.objects.create(
            name=org_name,
            email=email,
            phone_number=phone,
            org_type=OrganizationType.WAREHOUSE,
        )

        # 2. User Creation
        user = User.objects.create_user(
            email=email,
            password=password,
            first_name=data.get('first_name', 'Warehouse'),
            last_name=data.get('last_name', 'Manager'),
            phone_number=phone,
            role=UserRole.WAREHOUSE_MANAGER,
            organization=org
        )

        # 3. Warehouse Details
        wh_type = data.get('warehouse_type', WarehouseType.DESTINATION_WAREHOUSE)
        capacity = data.get('capacity', 5000)
        max_trucks = data.get('max_concurrent_trucks', 5)
        operating_hours = data.get('operating_hours', '24/7')
        special_handling = data.get('special_handling', [])

        # Location
        country = data.get('country', '')
        state = data.get('state', '')
        city = data.get('city', '')
        postal_code = data.get('postal_code', '')
        full_address = data.get('full_address', '')
        lat = data.get('latitude', None)
        lng = data.get('longitude', None)

        warehouse = Warehouse.objects.create(
            organization=org,
            name=data.get('warehouse_name', f"{org_name} Facility"),
            warehouse_type=wh_type,
            capacity=capacity,
            max_concurrent_trucks=max_trucks,
            operating_hours=operating_hours,
            special_handling=special_handling,
            country=country,
            state=state,
            city=city,
            address=full_address,
            latitude=lat,
            longitude=lng,
            layout_width=50,
            layout_depth=30,
            layout_height=6,
        )

        # 4. Initial Layout Generation (Optional)
        num_racks = int(data.get('num_racks', 4))
        num_shelves = int(data.get('num_shelves', 4))
        num_docks = int(data.get('num_docks', 3))

        for i in range(num_docks):
            DockBay.objects.create(
                warehouse=warehouse,
                dock_number=f"D-{(i+1):02d}",
                x_position=10 + (i*10),
                z_position=2,
            )

        for i in range(num_racks):
            rack = Rack.objects.create(
                warehouse=warehouse,
                rack_id=f"R-{(i+1):02d}",
                row_index=i // 2,
                col_index=i % 2,
                num_shelves=num_shelves,
                x_position=10 + (i*8),
                z_position=15,
            )
            for j in range(num_shelves):
                Shelf.objects.create(
                    rack=rack,
                    level=j+1,
                    max_weight=500.0,
                    available_volume=float(rack.shelf_width * rack.shelf_depth * rack.shelf_height)
                )

        # Generate Tokens
        refresh = RefreshToken.for_user(user)
        
        # Build user data for response
        user_data = {
            'id': user.id,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'role': user.role,
            'organization': user.organization_id,
            'organization_name': org.name,
        }

        return Response({
            "success": True,
            "message": "Warehouse registered successfully.",
            "data": {
                "user": user_data,
                "access": str(refresh.access_token),
                "refresh": str(refresh)
            }
        }, status=status.HTTP_201_CREATED)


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
