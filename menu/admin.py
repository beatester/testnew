from django.contrib import admin
from .models import Category, Product, BranchStock, StockMovement

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name']

class BranchStockInline(admin.TabularInline):
    model = BranchStock
    extra = 0

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'is_available', 'get_total_stock', 'created_at']
    list_filter = ['category', 'is_available', 'created_at']
    search_fields = ['name', 'description']
    list_editable = ['price', 'is_available']
    inlines = [BranchStockInline]
    
    def get_total_stock(self, obj):
        return obj.get_total_stock()
    get_total_stock.short_description = 'مجموع موجودی'

@admin.register(BranchStock)
class BranchStockAdmin(admin.ModelAdmin):
    list_display = ['product', 'branch', 'quantity', 'is_low_stock', 'last_updated', 'updated_by']
    list_filter = ['branch', 'last_updated']
    search_fields = ['product__name', 'branch__name']
    list_editable = ['quantity']
    
    def is_low_stock(self, obj):
        return obj.is_low_stock
    is_low_stock.boolean = True
    is_low_stock.short_description = 'موجودی کم'

@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ['product', 'branch', 'movement_type', 'quantity', 'created_by', 'created_at']
    list_filter = ['movement_type', 'branch', 'created_at']
    search_fields = ['product__name', 'branch__name', 'reason']
    readonly_fields = ['created_at', 'created_by']