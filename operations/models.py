from django.db import models
from django.conf import settings
from common.models import TimestampMixin
from common.enums import ShipmentEventType, ReservationStatus

class EmployeeProfile(TimestampMixin, models.Model):
    """
    Profile for an operations employee linked 1:1 to a User with role=EMPLOYEE.
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='employee_profile',
    )
    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.CASCADE,
        related_name='employees',
    )
    department = models.CharField(max_length=100, blank=True, default='OPERATIONS')
    operational_role = models.CharField(max_length=100, blank=True, default='STAFF')
    shift_type = models.CharField(max_length=50, blank=True, default='DAY')

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Employee Profile'
        verbose_name_plural = 'Employee Profiles'

    def __str__(self):
        return f"{self.user.full_name} ({self.department})"
class ShipmentEvent(models.Model):
    """
    Immutable timeline record for a shipment's lifecycle.
    Every operation (assign, dispatch, arrive, etc.) creates one of these.
    """
    shipment = models.ForeignKey(
        'shipments.Shipment',
        on_delete=models.CASCADE,
        related_name='events',
    )
    event_type = models.CharField(
        max_length=25,
        choices=ShipmentEventType.choices,
    )
    description = models.TextField(blank=True, default='')
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='shipment_events',
    )
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Shipment Event'
        verbose_name_plural = 'Shipment Events'

    def __str__(self):
        return f"{self.shipment.shipment_number} — {self.get_event_type_display()}"


class DockReservation(TimestampMixin, models.Model):
    """
    A reservation linking a shipment to a specific dock bay.
    Tracks check-in / check-out for SLA and detention calculations.
    """
    shipment = models.ForeignKey(
        'shipments.Shipment',
        on_delete=models.CASCADE,
        related_name='dock_reservations',
    )
    dock = models.ForeignKey(
        'warehouses.DockBay',
        on_delete=models.CASCADE,
        related_name='reservations',
    )
    reserved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='dock_reservations',
    )
    reserved_at = models.DateTimeField(auto_now_add=True)
    reservation_status = models.CharField(
        max_length=15,
        choices=ReservationStatus.choices,
        default=ReservationStatus.ACTIVE,
    )
    check_in_time = models.DateTimeField(null=True, blank=True)
    check_out_time = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-reserved_at']
        verbose_name = 'Dock Reservation'
        verbose_name_plural = 'Dock Reservations'

    def __str__(self):
        return f"{self.shipment.shipment_number} → {self.dock}"
