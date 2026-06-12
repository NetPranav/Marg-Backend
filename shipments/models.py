import uuid
from django.db import models
from django.conf import settings
from common.models import TimestampMixin
from common.enums import ShipmentType, ShipmentPriority, ShipmentStatus


def generate_shipment_number():
    """Generate a unique shipment number: SHP-XXXXXXXX."""
    return f"SHP-{uuid.uuid4().hex[:8].upper()}"


class Shipment(TimestampMixin, models.Model):
    """
    A shipment moving goods from a factory to a warehouse.
    Central entity connecting factories, warehouses, trucks, and drivers.
    """
    shipment_number = models.CharField(
        max_length=20, unique=True, default=generate_shipment_number, editable=False,
    )

    # Origin & Destination
    factory = models.ForeignKey(
        'factories.Factory',
        on_delete=models.CASCADE,
        related_name='shipments',
    )
    destination_warehouse = models.ForeignKey(
        'warehouses.Warehouse',
        on_delete=models.CASCADE,
        related_name='incoming_shipments',
    )

    # Assigned fleet
    assigned_truck = models.ForeignKey(
        'fleet.Truck',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='shipments',
    )
    assigned_driver = models.ForeignKey(
        'fleet.Driver',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='shipments',
    )

    # Classification
    shipment_type = models.CharField(
        max_length=20,
        choices=ShipmentType.choices,
        default=ShipmentType.FINISHED_GOODS,
    )
    priority = models.CharField(
        max_length=10,
        choices=ShipmentPriority.choices,
        default=ShipmentPriority.MEDIUM,
    )
    status = models.CharField(
        max_length=25,
        choices=ShipmentStatus.choices,
        default=ShipmentStatus.CREATED,
    )

    # Time tracking
    expected_dispatch_time = models.DateTimeField(null=True, blank=True)
    expected_arrival_time = models.DateTimeField(null=True, blank=True)
    actual_dispatch_time = models.DateTimeField(null=True, blank=True)
    actual_arrival_time = models.DateTimeField(null=True, blank=True)

    # Audit
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='created_shipments',
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Shipment'
        verbose_name_plural = 'Shipments'

    def __str__(self):
        return f"{self.shipment_number} ({self.get_status_display()})"
