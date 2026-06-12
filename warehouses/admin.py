from django.contrib import admin
from .models import Warehouse, DockBay


class DockBayInline(admin.TabularInline):
    model = DockBay
    extra = 1


@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ('name', 'organization', 'city', 'state', 'capacity', 'created_at')
    list_filter = ('organization', 'state')
    search_fields = ('name', 'city')
    inlines = [DockBayInline]


@admin.register(DockBay)
class DockBayAdmin(admin.ModelAdmin):
    list_display = ('dock_number', 'warehouse', 'status', 'dock_type')
    list_filter = ('status', 'dock_type', 'warehouse')
