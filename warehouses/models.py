from django.db import models
from common.models import TimestampMixin, AddressMixin
from common.enums import DockStatus, DockType


class Warehouse(TimestampMixin, AddressMixin, models.Model):
    """
    A warehouse/distribution center belonging to an organization.
    This is where shipments are received and stored.
    """
    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.CASCADE,
        related_name='warehouses',
    )
    name = models.CharField(max_length=255)
    latitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True,
    )
    longitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True,
    )
    capacity = models.PositiveIntegerField(
        default=0,
        help_text='Total storage capacity in square meters.',
    )
    # Layout Dimensions
    layout_width = models.FloatField(default=50.0)
    layout_depth = models.FloatField(default=30.0)
    layout_height = models.FloatField(default=6.0)

    class Meta:
        ordering = ['name']
        verbose_name = 'Warehouse'
        verbose_name_plural = 'Warehouses'

    def __str__(self):
        return f"{self.name} ({self.organization.name})"


class DockBay(TimestampMixin, models.Model):
    """
    A loading/unloading dock bay within a warehouse.
    Each warehouse can have multiple dock bays.
    """
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.CASCADE,
        related_name='dock_bays',
    )
    dock_number = models.CharField(max_length=20)
    status = models.CharField(
        max_length=20,
        choices=DockStatus.choices,
        default=DockStatus.AVAILABLE,
    )
    dock_type = models.CharField(
        max_length=20,
        choices=DockType.choices,
        default=DockType.BOTH,
    )
    x_position = models.FloatField(null=True, blank=True)
    z_position = models.FloatField(null=True, blank=True)

    class Meta:
        ordering = ['dock_number']
        verbose_name = 'Dock Bay'
        verbose_name_plural = 'Dock Bays'
        unique_together = ('warehouse', 'dock_number')

    def __str__(self):
        return f"Dock {self.dock_number} @ {self.warehouse.name}"

class Rack(TimestampMixin, models.Model):
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='racks')
    rack_id = models.CharField(max_length=50)
    x_position = models.FloatField(default=0.0)
    z_position = models.FloatField(default=0.0)
    shelf_width = models.FloatField(default=2.5)
    shelf_depth = models.FloatField(default=1.2)
    shelf_height = models.FloatField(default=1.5)
    num_shelves = models.IntegerField(default=4)

    class Meta:
        unique_together = ('warehouse', 'rack_id')

    def __str__(self):
        return f"Rack {self.rack_id} @ {self.warehouse.name}"

class Shelf(TimestampMixin, models.Model):
    rack = models.ForeignKey(Rack, on_delete=models.CASCADE, related_name='shelves')
    level = models.IntegerField()

    class Meta:
        unique_together = ('rack', 'level')

    def __str__(self):
        return f"{self.rack.rack_id} Level {self.level}"

class Parcel(TimestampMixin, models.Model):
    shelf = models.ForeignKey(Shelf, on_delete=models.SET_NULL, null=True, blank=True, related_name='parcels')
    parcel_id = models.CharField(max_length=50, unique=True)
    destination = models.CharField(max_length=255, default="Unknown")
    status = models.CharField(max_length=50, default="STORED")
    width = models.FloatField()
    height = models.FloatField()
    depth = models.FloatField()
    color = models.CharField(max_length=7, default="#C28E5F")

    def __str__(self):
        return f"Parcel {self.parcel_id}"
