from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from .views import CustomTokenObtainPairView, LogoutView, MeView, UserViewSet, WarehouseRegistrationView

router = DefaultRouter()
router.register(r'', UserViewSet, basename='user')

# Auth endpoints (wired under 'auth/' prefix in main urls.py)
auth_urlpatterns = [
    path('login/', CustomTokenObtainPairView.as_view(), name='auth-login'),
    path('refresh/', TokenRefreshView.as_view(), name='auth-refresh'),
    path('logout/', LogoutView.as_view(), name='auth-logout'),
    path('me/', MeView.as_view(), name='auth-me'),
    path('register-warehouse/', WarehouseRegistrationView.as_view(), name='auth-register-warehouse'),
]

# User CRUD endpoints (wired under 'users/' prefix in main urls.py)
user_urlpatterns = router.urls
