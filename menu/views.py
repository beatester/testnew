from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from accounts.permissions import IsBranchManager, IsCashier, IsKitchenStaff
from .models import Category, Product, BranchStock, StockMovement
from .serializers import (
    CategorySerializer, ProductSerializer, BranchStockSerializer, 
    StockMovementSerializer, StockUpdateSerializer
)

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            self.permission_classes = [IsAuthenticated, IsBranchManager]
        else:
            self.permission_classes = [IsAuthenticated]
        return super().get_permissions()

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            self.permission_classes = [IsAuthenticated, IsBranchManager]
        else:
            self.permission_classes = [IsAuthenticated]
        return super().get_permissions()
    
    @action(detail=False, methods=['get'], permission_classes=[])
    def top_products(self, request):
        """پرفروش‌ترین محصولات - بدون نیاز به لاگین"""
        top_products = Product.objects.filter(is_available=True).order_by('-id')[:10]
        serializer = self.get_serializer(top_products, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], permission_classes=[])
    def featured(self, request):
        """محصولات ویژه - بدون نیاز به لاگین"""
        featured = Product.objects.filter(is_available=True)[:6]
        serializer = self.get_serializer(featured, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], permission_classes=[])
    def customer_menu(self, request):
        """منوی کامل مشتری - بدون نیاز به لاگین"""
        products = Product.objects.filter(is_available=True)
        serializer = self.get_serializer(products, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def branch_stock(self, request, pk=None):
        """مشاهده موجودی محصول در شعبه کاربر"""
        product = self.get_object()
        user = request.user
        
        if not user.branch:
            return Response({'error': 'کاربر به شعبه‌ای اختصاص داده نشده'}, status=400)
        
        stock = product.get_stock_for_branch(user.branch)
        serializer = BranchStockSerializer(stock)
        return Response(serializer.data)

class BranchStockViewSet(viewsets.ModelViewSet):
    serializer_class = BranchStockSerializer
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            self.permission_classes = [IsAuthenticated]
        else:
            self.permission_classes = [IsAuthenticated]
        return super().get_permissions()
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'superadmin':
            return BranchStock.objects.all()
        elif user.branch:
            return BranchStock.objects.filter(branch=user.branch)
        else:
            return BranchStock.objects.none()
    
    def perform_create(self, serializer):
        serializer.save(branch=self.request.user.branch)
    
    @action(detail=True, methods=['post'])
    def update_stock(self, request, pk=None):
        """به‌روزرسانی موجودی انبار"""
        stock = self.get_object()
        user = request.user
        
        # چک کردن دسترسی
        if not user.can_manage_stock():
            return Response({'error': 'شما دسترسی لازم برای مدیریت انبار را ندارید'}, status=403)
        
        serializer = StockUpdateSerializer(data=request.data)
        if serializer.is_valid():
            old_quantity = stock.quantity
            new_quantity = serializer.validated_data['quantity']
            movement_type = serializer.validated_data['movement_type']
            reason = serializer.validated_data.get('reason', '')
            
            # ثبت حرکت انبار
            StockMovement.objects.create(
                product=stock.product,
                branch=stock.branch,
                movement_type=movement_type,
                quantity=new_quantity - old_quantity,
                previous_quantity=old_quantity,
                new_quantity=new_quantity,
                reason=reason,
                created_by=user
            )
            
            # به‌روزرسانی موجودی
            stock.quantity = new_quantity
            stock.updated_by = user
            stock.save()
            
            return Response({'message': 'موجودی با موفقیت به‌روزرسانی شد'})
        
        return Response(serializer.errors, status=400)
    
    @action(detail=False, methods=['get'])
    def low_stock(self, request):
        """محصولات با موجودی کم"""
        user = request.user
        if not user.branch:
            return Response({'error': 'کاربر به شعبه‌ای اختصاص داده نشده'}, status=400)
        
        low_stocks = BranchStock.objects.filter(
            branch=user.branch,
            quantity__lte=models.F('product__low_stock_threshold')
        ).select_related('product')
        
        serializer = self.get_serializer(low_stocks, many=True)
        return Response(serializer.data)

class StockMovementViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = StockMovementSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'superadmin':
            return StockMovement.objects.all()
        elif user.branch:
            return StockMovement.objects.filter(branch=user.branch)
        else:
            return StockMovement.objects.none()
    
    @action(detail=False, methods=['get'])
    def today(self, request):
        """حرکات انبار امروز"""
        from django.utils import timezone
        today = timezone.now().date()
        movements = self.get_queryset().filter(created_at__date=today)
        serializer = self.get_serializer(movements, many=True)
        return Response(serializer.data)

class CustomerMenuViewSet(viewsets.ReadOnlyModelViewSet):
    """API مخصوص مشتریان - بدون نیاز به لاگین"""
    serializer_class = ProductSerializer
    permission_classes = []
    
    def get_queryset(self):
        return Product.objects.filter(is_available=True)
    
    @action(detail=False, methods=['get'])
    def featured(self, request):
        """محصولات ویژه برای مشتریان"""
        featured = Product.objects.filter(is_available=True)[:6]
        serializer = self.get_serializer(featured, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def categories(self, request):
        """دسته‌بندی‌های موجود برای مشتریان"""
        categories = Category.objects.filter(is_active=True)
        serializer = CategorySerializer(categories, many=True)
        return Response(serializer.data)