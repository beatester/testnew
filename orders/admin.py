from django.contrib import admin
from .models import Order, OrderItem

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['total_price']

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'customer', 'branch', 'status', 'order_type', 'total_amount', 'created_at']
    list_filter = ['status', 'order_type', 'branch', 'created_at']
    search_fields = ['order_number', 'customer__username']
    ordering = ['-created_at']
    inlines = [OrderItemInline]
    readonly_fields = ['order_number', 'total_amount', 'created_at', 'updated_at']
    
    def get_readonly_fields(self, request, obj=None):
        if obj:  # editing an existing object
            return self.readonly_fields
        return []

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['order', 'product', 'quantity', 'price', 'total_price']
    list_filter = ['order__status', 'product__category']
    search_fields = ['order__order_number', 'product__name']