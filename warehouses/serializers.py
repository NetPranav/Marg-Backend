from rest_framework import serializers
from .models import Warehouse, DockBay


class DockBaySerializer(serializers.ModelSerializer):
    """Full CRUD serializer for DockBay."""
    warehouse_name = serializers.CharField(
        source='warehouse.name', read_only=True
    )

    class Meta:
        model = DockBay
        fields = (
            'id', 'warehouse', 'warehouse_name',
            'dock_number', 'status', 'dock_type',
            'x_position', 'z_position',
            'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'created_at', 'updated_at')


class WarehouseSerializer(serializers.ModelSerializer):
    """Full CRUD serializer for Warehouse."""
    organization_name = serializers.CharField(
        source='organization.name', read_only=True
    )
    dock_count = serializers.IntegerField(
        source='dock_bays.count', read_only=True
    )

    class Meta:
        model = Warehouse
        fields = (
            'id', 'organization', 'organization_name', 'name',
            'address', 'city', 'state', 'country',
            'latitude', 'longitude', 'capacity',
            'layout_width', 'layout_depth', 'layout_height',
            'dock_count', 'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'created_at', 'updated_at')


class WarehouseListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for dropdowns."""
    class Meta:
        model = Warehouse
        fields = ('id', 'name', 'city', 'state', 'organization')


class WarehouseDetailSerializer(WarehouseSerializer):
    """Warehouse detail with nested dock bays."""
    dock_bays = DockBaySerializer(many=True, read_only=True)

    class Meta(WarehouseSerializer.Meta):
        fields = WarehouseSerializer.Meta.fields + ('dock_bays',)

from .models import Rack, Shelf, Parcel

class ParcelSerializer(serializers.ModelSerializer):
    rack_id = serializers.SerializerMethodField()
    shelf_level = serializers.SerializerMethodField()
    
    class Meta:
        model = Parcel
        fields = ('id', 'parcel_id', 'shelf', 'width', 'height', 'depth', 'color', 'destination', 'status', 'rack_id', 'shelf_level')
        
    def get_rack_id(self, obj):
        return obj.shelf.rack.rack_id if obj.shelf else None
        
    def get_shelf_level(self, obj):
        return obj.shelf.level if obj.shelf else None

class ShelfSerializer(serializers.ModelSerializer):
    parcels = ParcelSerializer(many=True, read_only=True)
    utilization = serializers.SerializerMethodField()
    total_volume = serializers.SerializerMethodField()
    occupied_volume = serializers.SerializerMethodField()

    class Meta:
        model = Shelf
        fields = ('id', 'rack', 'level', 'utilization', 'total_volume', 'occupied_volume', 'parcels')

    def get_total_volume(self, obj):
        # volume of the shelf: shelf_width * shelf_depth * shelf_height
        return obj.rack.shelf_width * obj.rack.shelf_depth * obj.rack.shelf_height

    def get_occupied_volume(self, obj):
        volume = sum([p.width * p.height * p.depth for p in obj.parcels.all()])
        return volume

    def get_utilization(self, obj):
        tv = self.get_total_volume(obj)
        ov = self.get_occupied_volume(obj)
        return ov / tv if tv > 0 else 0

class RackSerializer(serializers.ModelSerializer):
    shelves = ShelfSerializer(many=True, read_only=True)

    class Meta:
        model = Rack
        fields = (
            'id', 'warehouse', 'rack_id', 'x_position', 'z_position',
            'shelf_width', 'shelf_depth', 'shelf_height', 'num_shelves', 'shelves'
        )
