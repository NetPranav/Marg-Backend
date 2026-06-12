from django.contrib import admin
from .models import Shipment


@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    list_display = (
        'shipment_number', 'factory', 'destination_warehouse',
        'status', 'priority', 'assigned_truck', 'created_at',
    )
    list_filter = ('status', 'priority', 'shipment_type')
    search_fields = ('shipment_number',)
    readonly_fields = ('shipment_number',)
