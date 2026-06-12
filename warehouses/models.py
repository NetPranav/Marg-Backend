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

    class Meta:
        ordering = ['dock_number']
        verbose_name = 'Dock Bay'
        verbose_name_plural = 'Dock Bays'
        unique_together = ('warehouse', 'dock_number')

    def __str__(self):
        return f"Dock {self.dock_number} @ {self.warehouse.name}"
