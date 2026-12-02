from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import RegisteredUserViewSet

router = DefaultRouter()
router.register(r"users", RegisteredUserViewSet, basename="user")

urlpatterns = [
    path("", include(router.urls)),
]