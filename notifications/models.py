from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Notification(models.Model):
    TYPE_CHOICES = [
        ('order', 'سفارش'),
        ('payment', 'پرداخت'),
        ('system', 'سیستم'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="کاربر")
    title = models.CharField(max_length=200, verbose_name="عنوان")
    message = models.TextField(verbose_name="پیام")
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES, verbose_name="نوع نوتیفیکیشن")
    is_read = models.BooleanField(default=False, verbose_name="خوانده شده")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    
    class Meta:
        verbose_name = "نوتیفیکیشن"
        verbose_name_plural = "نوتیفیکیشن‌ها"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.user.username}"