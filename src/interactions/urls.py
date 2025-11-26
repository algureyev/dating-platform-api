from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import UserInteractionViewSet

router = DefaultRouter()
router.register(r'interactions', UserInteractionViewSet)

urlpatterns = [
    path('', include(router.urls)),
]


