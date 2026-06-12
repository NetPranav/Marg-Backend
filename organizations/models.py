from django.db import models
from common.models import TimestampMixin, AddressMixin


class Organization(TimestampMixin, AddressMixin, models.Model):
    """
    A company/organization on the LogiMind platform.
    Acts as the top-level tenant — all data is scoped to an organization.
    """
    name = models.CharField(max_length=255)
    email = models.EmailField(blank=True, default='')
    phone_number = models.CharField(max_length=15, blank=True, default='')
    gst_number = models.CharField(
        max_length=15, unique=True, blank=True, null=True,
        help_text='15-digit GST Identification Number',
    )

    class Meta:
        ordering = ['name']
        verbose_name = 'Organization'
        verbose_name_plural = 'Organizations'

    def __str__(self):
        return self.name
