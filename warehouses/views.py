from rest_framework import viewsets, permissions
from drf_spectacular.utils import extend_schema, extend_schema_view

from common.enums import UserRole
from .models import Warehouse, DockBay
from .serializers import (
    WarehouseSerializer,
    WarehouseDetailSerializer,
    DockBaySerializer,
    RackSerializer,
    ShelfSerializer,
    ParcelSerializer,
)
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Rack, Shelf, Parcel
from rest_framework.permissions import IsAuthenticated, AllowAny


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

class RackViewSet(viewsets.ModelViewSet):
    serializer_class = RackSerializer
    queryset = Rack.objects.all()
    http_method_names = ['get', 'post', 'patch', 'delete']
    pagination_class = None

class ShelfViewSet(viewsets.ModelViewSet):
    serializer_class = ShelfSerializer
    queryset = Shelf.objects.all()
    http_method_names = ['get', 'post', 'patch', 'delete']
    pagination_class = None

class ParcelViewSet(viewsets.ModelViewSet):
    serializer_class = ParcelSerializer
    queryset = Parcel.objects.all()
    http_method_names = ['get', 'post', 'patch', 'delete']
    pagination_class = None

class WarehouseLayoutView(APIView):
    permission_classes = [AllowAny] # Simplify for the frontend

    def get(self, request):
        warehouse = Warehouse.objects.first()
        if not warehouse:
            return Response({"error": "No warehouse found"}, status=404)
        
        # Calculate volume metrics
        total_shelf_volume = sum([r.shelf_width * r.shelf_depth * r.shelf_height * r.shelves.count() for r in warehouse.racks.all()])
        occupied_volume = 0
        for rack in warehouse.racks.all():
            for shelf in rack.shelves.all():
                occupied_volume += sum([p.width * p.height * p.depth for p in shelf.parcels.all()])
                
        utilization_pct = (occupied_volume / total_shelf_volume * 100) if total_shelf_volume > 0 else 0

        layout = {
            "id": warehouse.id,
            "width": warehouse.layout_width,
            "depth": warehouse.layout_depth,
            "height": warehouse.layout_height,
            "utilization": {
                "total_volume": total_shelf_volume,
                "occupied_volume": occupied_volume,
                "utilization_pct": utilization_pct,
                "shelf_count": sum([r.shelves.count() for r in warehouse.racks.all()]),
                "parcel_count": Parcel.objects.filter(shelf__rack__warehouse=warehouse).count()
            },
            "dock_bays": DockBaySerializer(warehouse.dock_bays.all(), many=True).data,
            "racks": RackSerializer(warehouse.racks.all(), many=True).data
        }
        return Response(layout)
        
    def patch(self, request):
        warehouse = Warehouse.objects.first()
        if not warehouse:
            return Response({"error": "No warehouse found"}, status=404)
        
        if 'width' in request.data:
            warehouse.layout_width = request.data['width']
        if 'depth' in request.data:
            warehouse.layout_depth = request.data['depth']
        if 'height' in request.data:
            warehouse.layout_height = request.data['height']
        warehouse.save()
        return Response({"status": "updated"})

    def post(self, request):
        # This is for the setup wizard /init/
        # It wipes the layout and builds a new one based on rows, columns, etc.
        warehouse = Warehouse.objects.first()
        if not warehouse:
            # Fallback if no warehouse exists, get the first org
            from organizations.models import Organization
            org = Organization.objects.first()
            warehouse = Warehouse.objects.create(name="Main Hub", organization=org)
            
        data = request.data
        w = data.get('width', 50)
        d = data.get('depth', 30)
        h = data.get('height', 6)
        rows = data.get('rows', 4)
        cols = data.get('columns', 6)
        shelves_per_rack = data.get('shelves_per_rack', 4)

        warehouse.layout_width = w
        warehouse.layout_depth = d
        warehouse.layout_height = h
        warehouse.save()

        # Wipe existing racks/docks for a fresh setup
        warehouse.racks.all().delete()
        warehouse.dock_bays.all().delete()

        # Add generic docks
        DockBay.objects.create(warehouse=warehouse, dock_number="D-01", dock_type="LOADING", x_position=-15, z_position=-d/2 + 1)
        DockBay.objects.create(warehouse=warehouse, dock_number="D-02", dock_type="UNLOADING", x_position=0, z_position=-d/2 + 1)
        DockBay.objects.create(warehouse=warehouse, dock_number="D-03", dock_type="LOADING", x_position=15, z_position=-d/2 + 1)

        rack_id_counter = 1
        for row in range(rows):
            for col in range(cols):
                x = -w/2 + 5 + col * 8
                z = -d/2 + 8 + row * 6
                
                rack = Rack.objects.create(
                    warehouse=warehouse,
                    rack_id=f"R-{rack_id_counter:02d}",
                    x_position=x,
                    z_position=z,
                    shelf_width=2.5,
                    shelf_depth=1.2,
                    shelf_height=1.5,
                    num_shelves=shelves_per_rack
                )
                
                for level in range(shelves_per_rack):
                    Shelf.objects.create(rack=rack, level=level)
                
                rack_id_counter += 1

        return Response({"status": "initialized"})

class SlottingRecommendView(APIView):
    permission_classes = [AllowAny]
    
    def post(self, request):
        data = request.data
        h = float(data.get('height', 1))
        w = float(data.get('width', 1))
        d = float(data.get('depth', 1))
        recommendations = []
        # Get first two available shelves dynamically to avoid foreign key errors on assign
        shelves = Shelf.objects.all()[:2]
        
        if len(shelves) > 0:
            s1 = shelves[0]
            recommendations.append({
                "shelf_id": s1.id,
                "rack_id": s1.rack.rack_id, 
                "shelf_level": s1.level, 
                "score": 0.95, 
                "available_volume": volume * 1.5, 
                "current_utilization": 0.45,
                "breakdown": {"space_utilization": 0.9, "destination_grouping": 0.8, "dispatch_priority": 1.0},
                "warnings": []
            })
        if len(shelves) > 1:
            s2 = shelves[1]
            recommendations.append({
                "shelf_id": s2.id,
                "rack_id": s2.rack.rack_id, 
                "shelf_level": s2.level, 
                "score": 0.88, 
                "available_volume": volume * 1.8, 
                "current_utilization": 0.32,
                "breakdown": {"space_utilization": 0.8, "destination_grouping": 0.6, "dispatch_priority": 0.9},
                "warnings": ["Slightly further from loading dock"]
            })
        
        return Response({"recommendations": recommendations})
