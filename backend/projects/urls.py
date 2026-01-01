from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProjectViewSet, MasterDataViewSet

router = DefaultRouter()
router.register(r'master-data', MasterDataViewSet)
router.register(r'', ProjectViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
