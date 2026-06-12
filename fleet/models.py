from django.db import models
from django.conf import settings
from common.models import TimestampMixin
from common.enums import TruckStatus


class Driver(TimestampMixin, models.Model):
    """
    Extended driver profile linked 1:1 to a User with role=DRIVER.
    Stores license, identity, and availability info.
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='driver_profile',
    )
    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.CASCADE,
        related_name='drivers',
    )
    license_number = models.CharField(max_length=50, unique=True)
    license_expiry = models.DateField(null=True, blank=True)
    aadhaar_number = models.CharField(
        max_length=12, blank=True, default='',
        help_text='12-digit Aadhaar number',
    )
    emergency_contact = models.CharField(max_length=15, blank=True, default='')
    is_available = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Driver'
        verbose_name_plural = 'Drivers'

    def __str__(self):
        return f"{self.user.full_name} ({self.license_number})"


class Truck(TimestampMixin, models.Model):
    """
    A truck/vehicle belonging to an organization's fleet.
    """
    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.CASCADE,
        related_name='trucks',
    )
    registration_number = models.CharField(max_length=20, unique=True)
    vehicle_type = models.CharField(max_length=50, blank=True, default='')
    capacity_kg = models.DecimalField(
        max_digits=10, decimal_places=2, default=0,
        help_text='Maximum load capacity in kilograms',
    )
    volume_m3 = models.DecimalField(
        max_digits=8, decimal_places=2, default=0,
        help_text='Cargo volume in cubic meters',
    )
    manufacturing_year = models.PositiveIntegerField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=TruckStatus.choices,
        default=TruckStatus.AVAILABLE,
    )
    assigned_driver = models.OneToOneField(
        Driver,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='assigned_truck',
    )

    class Meta:
        ordering = ['registration_number']
        verbose_name = 'Truck'
        verbose_name_plural = 'Trucks'

    def __str__(self):
        return f"{self.registration_number} ({self.get_status_display()})"
