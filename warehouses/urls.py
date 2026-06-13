from rest_framework.routers import DefaultRouter
from .views import WarehouseViewSet, DockBayViewSet, RackViewSet, ShelfViewSet, ParcelViewSet

router = DefaultRouter()
router.register(r'', WarehouseViewSet, basename='warehouse')

dock_router = DefaultRouter()
dock_router.register(r'', DockBayViewSet, basename='dock')

rack_router = DefaultRouter()
rack_router.register(r'', RackViewSet, basename='rack')

shelf_router = DefaultRouter()
shelf_router.register(r'', ShelfViewSet, basename='shelf')

parcel_router = DefaultRouter()
parcel_router.register(r'', ParcelViewSet, basename='parcel')

warehouse_urlpatterns = router.urls
dock_urlpatterns = dock_router.urls
rack_urlpatterns = rack_router.urls
shelf_urlpatterns = shelf_router.urls
parcel_urlpatterns = parcel_router.urls
