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
