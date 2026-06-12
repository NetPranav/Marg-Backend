from rest_framework.routers import DefaultRouter
from .views import WarehouseViewSet, DockBayViewSet

router = DefaultRouter()
router.register(r'', WarehouseViewSet, basename='warehouse')

dock_router = DefaultRouter()
dock_router.register(r'', DockBayViewSet, basename='dock')

warehouse_urlpatterns = router.urls
dock_urlpatterns = dock_router.urls
