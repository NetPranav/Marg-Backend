from django.urls import path
from .dashboard_views import (
    FactoryDashboardView,
    WarehouseDashboardView,
    DriverDashboardView,
)

dashboard_urlpatterns = [
    path('factory/', FactoryDashboardView.as_view(), name='dashboard-factory'),
    path('warehouse/', WarehouseDashboardView.as_view(), name='dashboard-warehouse'),
    path('driver/', DriverDashboardView.as_view(), name='dashboard-driver'),
]
