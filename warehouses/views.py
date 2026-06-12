from rest_framework import viewsets, permissions
from drf_spectacular.utils import extend_schema, extend_schema_view

from common.enums import UserRole
from .models import Warehouse, DockBay
from .serializers import (
    WarehouseSerializer,
    WarehouseListSerializer,
    WarehouseDetailSerializer,
    DockBaySerializer,
)


@extend_schema_view(
    list=extend_schema(tags=['Warehouses'], summary='List warehouses'),
    create=extend_schema(tags=['Warehouses'], summary='Create a warehouse'),
    retrieve=extend_schema(tags=['Warehouses'], summary='Get warehouse detail'),
    partial_update=extend_schema(tags=['Warehouses'], summary='Update a warehouse'),
    destroy=extend_schema(tags=['Warehouses'], summary='Delete a warehouse'),
)
class WarehouseViewSet(viewsets.ModelViewSet):
    """
    Warehouse management.

    - Super Admin: full CRUD on all warehouses.
    - Warehouse Manager: full CRUD on own organization's warehouses.
    - Others: read-only access to own organization's warehouses.
    """
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_serializer_class(self):
        if self.action == 'list':
            return WarehouseListSerializer
        if self.action == 'retrieve':
            return WarehouseDetailSerializer
        return WarehouseSerializer

    def get_queryset(self):
        user = self.request.user
        qs = Warehouse.objects.select_related('organization').prefetch_related('dock_bays')
        if user.role == UserRole.SUPER_ADMIN:
            return qs.all()
        return qs.filter(organization=user.organization)

    def perform_create(self, serializer):
        user = self.request.user
        if user.role != UserRole.SUPER_ADMIN:
            serializer.save(organization=user.organization)
        else:
            serializer.save()


@extend_schema_view(
    list=extend_schema(tags=['Docks'], summary='List dock bays'),
    create=extend_schema(tags=['Docks'], summary='Create a dock bay'),
    retrieve=extend_schema(tags=['Docks'], summary='Get dock bay detail'),
    partial_update=extend_schema(tags=['Docks'], summary='Update a dock bay'),
    destroy=extend_schema(tags=['Docks'], summary='Delete a dock bay'),
)
class DockBayViewSet(viewsets.ModelViewSet):
    """
    Dock Bay management.

    - Super Admin: full CRUD on all docks.
    - Warehouse Manager: full CRUD on docks in own organization's warehouses.
    - Others: read-only access.
    """
    serializer_class = DockBaySerializer
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_queryset(self):
        user = self.request.user
        qs = DockBay.objects.select_related('warehouse', 'warehouse__organization')
        if user.role == UserRole.SUPER_ADMIN:
            return qs.all()
        return qs.filter(warehouse__organization=user.organization)
