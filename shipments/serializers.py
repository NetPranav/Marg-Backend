from rest_framework import serializers
from .models import Shipment


class ShipmentSerializer(serializers.ModelSerializer):
    """Full detail serializer for Shipment."""
    factory_name = serializers.CharField(source='factory.name', read_only=True)
    warehouse_name = serializers.CharField(
        source='destination_warehouse.name', read_only=True
    )
    truck_reg = serializers.CharField(
        source='assigned_truck.registration_number', read_only=True, default=None
    )
    driver_name = serializers.CharField(
        source='assigned_driver.user.full_name', read_only=True, default=None
    )
    created_by_name = serializers.CharField(
        source='created_by.full_name', read_only=True, default=None
    )

    class Meta:
        model = Shipment
        fields = (
            'id', 'shipment_number',
            'factory', 'factory_name',
            'destination_warehouse', 'warehouse_name',
            'assigned_truck', 'truck_reg',
            'assigned_driver', 'driver_name',
            'shipment_type', 'priority', 'status',
            'expected_dispatch_time', 'expected_arrival_time',
            'actual_dispatch_time', 'actual_arrival_time',
            'created_by', 'created_by_name',
            'created_at', 'updated_at',
        )
        read_only_fields = (
            'id', 'shipment_number', 'created_by', 'created_at', 'updated_at',
        )


class ShipmentListSerializer(serializers.ModelSerializer):
    """Lightweight list serializer for Shipment tables."""
    factory_name = serializers.CharField(source='factory.name', read_only=True)
    warehouse_name = serializers.CharField(
        source='destination_warehouse.name', read_only=True
    )

    class Meta:
        model = Shipment
        fields = (
            'id', 'shipment_number',
            'factory_name', 'warehouse_name',
            'shipment_type', 'priority', 'status',
            'expected_arrival_time', 'created_at',
        )


class ShipmentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a new shipment."""

    class Meta:
        model = Shipment
        fields = (
            'factory', 'destination_warehouse',
            'assigned_truck', 'assigned_driver',
            'shipment_type', 'priority',
            'expected_dispatch_time', 'expected_arrival_time',
        )
