from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="نام دسته‌بندی")
    description = models.TextField(blank=True, null=True, verbose_name="توضیحات")
    image = models.ImageField(upload_to='categories/', blank=True, null=True, verbose_name="تصویر")
    is_active = models.BooleanField(default=True, verbose_name="فعال")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    
    class Meta:
        verbose_name = "دسته‌بندی"
        verbose_name_plural = "دسته‌بندی‌ها"
    
    def __str__(self):
        return self.name

class Product(models.Model):
    name = models.CharField(max_length=200, verbose_name="نام محصول")
    description = models.TextField(blank=True, null=True, verbose_name="توضیحات")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name="دسته‌بندی")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="قیمت")
    image = models.ImageField(upload_to='products/', blank=True, null=True, verbose_name="تصویر")
    is_available = models.BooleanField(default=True, verbose_name="موجود")
    preparation_time = models.PositiveIntegerField(default=0, verbose_name="زمان آماده‌سازی (دقیقه)")
    
    # حداقل موجودی برای هشدار (سراسری)
    low_stock_threshold = models.PositiveIntegerField(default=5, verbose_name="حداقل موجودی هشدار")
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاریخ به‌روزرسانی")
    
    class Meta:
        verbose_name = "محصول"
        verbose_name_plural = "محصولات"
    
    def __str__(self):
        return f"{self.name} - {self.price} تومان"
    
    def get_stock_for_branch(self, branch):
        """گرفتن موجودی محصول برای شعبه خاص"""
        stock, created = BranchStock.objects.get_or_create(
            product=self,
            branch=branch,
            defaults={'quantity': 0}
        )
        return stock
    
    def get_total_stock(self):
        """مجموع موجودی در همه شعبات"""
        return BranchStock.objects.filter(product=self).aggregate(
            total=models.Sum('quantity')
        )['total'] or 0

class BranchStock(models.Model):
    """مدیریت موجودی انبار هر شعبه"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="محصول")
    branch = models.ForeignKey('branches.Branch', on_delete=models.CASCADE, verbose_name="شعبه")
    quantity = models.PositiveIntegerField(default=0, verbose_name="تعداد موجودی")
    last_updated = models.DateTimeField(auto_now=True, verbose_name="آخرین به‌روزرسانی")
    updated_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="به‌روزرسانی توسط")
    
    class Meta:
        verbose_name = "موجودی انبار شعبه"
        verbose_name_plural = "موجودی انبار شعبات"
        unique_together = ['product', 'branch']
    
    def __str__(self):
        return f"{self.product.name} - {self.branch.name}: {self.quantity} عدد"
    
    @property
    def is_low_stock(self):
        """بررسی موجودی کم"""
        return self.quantity <= self.product.low_stock_threshold
    
    def decrease_stock(self, quantity, user=None):
        """کاهش موجودی"""
        if self.quantity >= quantity:
            self.quantity -= quantity
            self.updated_by = user
            self.save()
            return True
        return False
    
    def increase_stock(self, quantity, user=None):
        """افزایش موجودی"""
        self.quantity += quantity
        self.updated_by = user
        self.save()

class StockMovement(models.Model):
    """گزارش حرکات انبار"""
    MOVEMENT_TYPES = [
        ('in', 'ورود به انبار'),
        ('out', 'خروج از انبار'),
        ('adjustment', 'تنظیم دستی'),
        ('waste', 'ضایعات'),
        ('transfer', 'انتقال بین شعبات'),
    ]
    
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="محصول")
    branch = models.ForeignKey('branches.Branch', on_delete=models.CASCADE, verbose_name="شعبه")
    movement_type = models.CharField(max_length=20, choices=MOVEMENT_TYPES, verbose_name="نوع حرکت")
    quantity = models.IntegerField(verbose_name="تعداد")
    previous_quantity = models.IntegerField(verbose_name="مقدار قبلی")
    new_quantity = models.IntegerField(verbose_name="مقدار جدید")
    reason = models.TextField(blank=True, null=True, verbose_name="دلیل")
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="ثبت توسط")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ثبت")
    
    class Meta:
        verbose_name = "حرکت انبار"
        verbose_name_plural = "حرکات انبار"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_movement_type_display()} - {self.product.name} - {self.quantity} عدد"