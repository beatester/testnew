from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from accounts.permissions import IsBranchManager, IsCashier, IsKitchenStaff
from .models import Order, OrderItem
from .serializers import OrderSerializer, OrderItemSerializer

User = get_user_model()

class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    
    def get_permissions(self):
        if self.action in ['create']:
            self.permission_classes = [IsAuthenticated, IsCashier]
        elif self.action in ['update', 'partial_update']:
            self.permission_classes = [IsAuthenticated, IsBranchManager]
        elif self.action in ['destroy']:
            self.permission_classes = [IsAuthenticated, IsBranchManager]
        else:
            self.permission_classes = [IsAuthenticated]
        return super().get_permissions()
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'superadmin':
            return Order.objects.all()
        elif user.role == 'branch_manager':
            return Order.objects.filter(branch=user.branch)
        elif user.role == 'cashier':
            return Order.objects.filter(branch=user.branch)
        elif user.role == 'kitchen_staff':
            return Order.objects.filter(branch=user.branch, status__in=['confirmed', 'preparing'])
        else:
            return Order.objects.filter(customer=user)
    
    @action(detail=True, methods=['post'])
    def confirm_order(self, request, pk=None):
        order = self.get_object()
        if request.user.role in ['branch_manager', 'kitchen_staff']:
            order.status = 'confirmed'
            order.save()
            return Response({'status': 'Order confirmed'})
        return Response({'error': 'Permission denied'}, status=403)
    
    @action(detail=True, methods=['post'])
    def start_preparing(self, request, pk=None):
        order = self.get_object()
        if request.user.role == 'kitchen_staff':
            order.status = 'preparing'
            order.save()
            return Response({'status': 'Order is being prepared'})
        return Response({'error': 'Permission denied'}, status=403)
    
    @action(detail=True, methods=['post'])
    def mark_ready(self, request, pk=None):
        order = self.get_object()
        if request.user.role == 'kitchen_staff':
            order.status = 'ready'
            order.save()
            return Response({'status': 'Order is ready'})
        return Response({'error': 'Permission denied'}, status=403)

class OrderItemViewSet(viewsets.ModelViewSet):
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            self.permission_classes = [IsAuthenticated, IsCashier]
        else:
            self.permission_classes = [IsAuthenticated]
        return super().get_permissions()