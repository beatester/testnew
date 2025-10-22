from django.db import models
from django.contrib.auth import get_user_model
from menu.models import Product

User = get_user_model()

class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'در انتظار'),
        ('confirmed', 'تأیید شده'),
        ('preparing', 'در حال آماده‌سازی'),
        ('ready', 'آماده'),
        ('delivered', 'تحویل داده شده'),
        ('cancelled', 'لغو شده'),
    ]
    
    ORDER_TYPE_CHOICES = [
        ('dine_in', 'در سالن'),
        ('takeaway', 'بیرون بر'),
        ('delivery', 'تحویل در محل'),
    ]
    
    customer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="مشتری")
    branch = models.ForeignKey('branches.Branch', on_delete=models.CASCADE, verbose_name="شعبه")
    order_number = models.CharField(max_length=50, unique=True, verbose_name="شماره سفارش")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="وضعیت")
    order_type = models.CharField(max_length=20, choices=ORDER_TYPE_CHOICES, default='dine_in', verbose_name="نوع سفارش")
    table_number = models.PositiveIntegerField(null=True, blank=True, verbose_name="شماره میز")
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="مجموع کل")
    notes = models.TextField(blank=True, null=True, verbose_name="یادداشت‌ها")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاریخ به‌روزرسانی")
    
    class Meta:
        verbose_name = "سفارش"
        verbose_name_plural = "سفارشات"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"سفارش {self.order_number} - {self.get_status_display()}"
    
    def save(self, *args, **kwargs):
        if not self.order_number:
            # ایجاد شماره سفارش منحصر به فرد
            import uuid
            self.order_number = str(uuid.uuid4())[:8].upper()
        super().save(*args, **kwargs)

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name="سفارش")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="محصول")
    quantity = models.PositiveIntegerField(default=1, verbose_name="تعداد")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="قیمت واحد")
    total_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="قیمت کل")
    
    class Meta:
        verbose_name = "آیتم سفارش"
        verbose_name_plural = "آیتم‌های سفارش"
    
    def __str__(self):
        return f"{self.product.name} x {self.quantity}"
    
    def save(self, *args, **kwargs):
        self.total_price = self.price * self.quantity
        super().save(*args, **kwargs)