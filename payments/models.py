from django.db import models
from django.contrib.auth import get_user_model
from orders.models import Order

User = get_user_model()

class Payment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'در انتظار پرداخت'),
        ('paid', 'پرداخت شده'),
        ('failed', 'ناموفق'),
        ('refunded', 'بازگشت داده شده'),
    ]
    
    PAYMENT_METHOD_CHOICES = [
        ('cash', 'نقدی'),
        ('card', 'کارتخوان'),
        ('online', 'آنلاین'),
        ('wallet', 'کیف پول'),
    ]
    
    order = models.ForeignKey(Order, on_delete=models.CASCADE, verbose_name="سفارش")
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="مبلغ")
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, verbose_name="روش پرداخت")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="وضعیت")
    transaction_id = models.CharField(max_length=100, blank=True, null=True, verbose_name="شناسه تراکنش")
    gateway_response = models.JSONField(default=dict, blank=True, verbose_name="پاسخ درگاه")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاریخ به‌روزرسانی")
    
    class Meta:
        verbose_name = "پرداخت"
        verbose_name_plural = "پرداخت‌ها"
    
    def __str__(self):
        return f"پرداخت سفارش {self.order.order_number} - {self.amount} تومان"

class Wallet(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="کاربر")
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="موجودی")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    
    class Meta:
        verbose_name = "کیف پول"
        verbose_name_plural = "کیف پول‌ها"
    
    def __str__(self):
        return f"کیف پول {self.user.username} - {self.balance} تومان"
    
    def add_balance(self, amount):
        """افزایش موجودی"""
        self.balance += amount
        self.save()
    
    def deduct_balance(self, amount):
        """کاهش موجودی"""
        if self.balance >= amount:
            self.balance -= amount
            self.save()
            return True
        return False