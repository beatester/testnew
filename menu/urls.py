from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CategoryViewSet, ProductViewSet, BranchStockViewSet, 
    StockMovementViewSet, CustomerMenuViewSet
)

router = DefaultRouter()
router.register(r'categories', CategoryViewSet)
router.register(r'products', ProductViewSet)
router.register(r'branch-stock', BranchStockViewSet, basename='branch-stock')
router.register(r'stock-movements', StockMovementViewSet, basename='stock-movements')
router.register(r'customer-menu', CustomerMenuViewSet, basename='customer-menu')

urlpatterns = [
    path('', include(router.urls)),
]