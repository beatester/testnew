from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _
from branches.models import Branch
from django.utils import timezone


class User(AbstractUser):
    ROLE_CHOICES = [
        ('superadmin', _('مدیر کل')),
        ('branch_manager', _('مدیر شعبه')),
        ('cashier', _('صندوق')),
        ('cook', _('آشپز')),
        ('bar', _('بار')),
        ('waiter', _('ویتر')),
        ('warehouse_manager', _('انباردار')),
        ('accountant', _('حسابدار')),
        ('customer', _('مشتری')),
    ]
    
    email = models.EmailField(_('ایمیل'), unique=True)
    phone = models.CharField(_('تلفن'), max_length=20, blank=True)
    role = models.CharField(_('نقش'), max_length=20, choices=ROLE_CHOICES, default='customer')
    branch = models.ForeignKey(
        Branch, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        verbose_name=_('شعبه'),
        related_name='staff_members'
    )
    points = models.IntegerField(_('امتیاز'), default=0)
    is_active = models.BooleanField(_('فعال'), default=True)
    created_at = models.DateTimeField(_('تاریخ ایجاد'), auto_now_add=True)
    updated_at = models.DateTimeField(_('تاریخ به‌روزرسانی'), auto_now=True)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'phone']
    
    class Meta:
        verbose_name = _('کاربر')
        verbose_name_plural = _('کاربران')
        ordering = ['-date_joined']
    
    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"
    
    @property
    def full_name(self):
        return self.get_full_name() or self.username
    
    def add_points(self, points):
        """Add loyalty points to user account"""
        self.points += points
        self.save(update_fields=['points'])
    
    def use_points(self, points):
        """Use loyalty points if available"""
        if self.points >= points:
            self.points -= points
            self.save(update_fields=['points'])
            return True
        return False
    
    def can_access_branch(self, branch):
        """Check if user can access specific branch"""
        if self.role in ['superadmin', 'accountant']:
            return True
        return self.branch == branch
    
    def get_accessible_branches(self):
        """Get list of branches user can access"""
        if self.role in ['superadmin', 'accountant']:
            return Branch.objects.all()
        if self.branch:
            return Branch.objects.filter(id=self.branch.id)
        return Branch.objects.none()


class Profile(models.Model):
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='profile',
        verbose_name=_('کاربر')
    )
    national_code = models.CharField(_('کد ملی'), max_length=10, blank=True)
    birth_date = models.DateField(_('تاریخ تولد'), null=True, blank=True)
    address = models.TextField(_('آدرس'), blank=True)
    postal_code = models.CharField(_('کد پستی'), max_length=10, blank=True)
    avatar = models.ImageField(_('تصویر پروفایل'), upload_to='avatars/', null=True, blank=True)
    preferences = models.JSONField(_('ترجیحات'), default=dict, blank=True)
    
    class Meta:
        verbose_name = _('پروفایل')
        verbose_name_plural = _('پروفایل‌ها')
    
    def __str__(self):
        return f"پروفایل {self.user.full_name}"


class AccountingPeriod(models.Model):
    """دوره‌های حسابداری"""
    PERIOD_TYPES = [
        ('daily', _('روزانه')),
        ('weekly', _('هفتگی')),
        ('monthly', _('ماهانه')),
        ('yearly', _('سالانه')),
        ('custom', _('بازه دلخواه')),
    ]
    
    branch = models.ForeignKey(
        Branch, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        verbose_name=_('شعبه'),
        related_name='accounting_periods'
    )
    period_type = models.CharField(
        _('نوع دوره'), 
        max_length=20, 
        choices=PERIOD_TYPES
    )
    start_date = models.DateTimeField(_('تاریخ شروع'))
    end_date = models.DateTimeField(_('تاریخ پایان'))
    is_active = models.BooleanField(_('فعال'), default=True)
    created_at = models.DateTimeField(_('تاریخ ایجاد'), auto_now_add=True)
    
    class Meta:
        verbose_name = _('دوره حسابداری')
        verbose_name_plural = _('دوره‌های حسابداری')
        ordering = ['-start_date']
    
    def __str__(self):
        branch_name = f"شعبه {self.branch.name}" if self.branch else "کل شعب"
        return f"{self.get_period_type_display()} - {branch_name} ({self.start_date.date()})"


class FinancialTransaction(models.Model):
    """تراکنش‌های مالی"""
    TRANSACTION_TYPES = [
        ('sale', _('فروش')),
        ('purchase', _('خرید')),
        ('expense', _('هزینه')),
        ('transfer', _('انتقال')),
        ('adjustment', _('تنظیم')),
        ('salary', _('حقوق')),
        ('tax', _('مالیات')),
    ]
    
    branch = models.ForeignKey(
        Branch, 
        on_delete=models.CASCADE,
        verbose_name=_('شعبه'),
        related_name='financial_transactions'
    )
    transaction_type = models.CharField(
        _('نوع تراکنش'), 
        max_length=20, 
        choices=TRANSACTION_TYPES
    )
    amount = models.DecimalField(_('مبلغ'), max_digits=15, decimal_places=2)
    description = models.TextField(_('توضیحات'))
    reference_id = models.CharField(_('شناسه مرجع'), max_length=100, null=True, blank=True)
    accounting_period = models.ForeignKey(
        AccountingPeriod,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('دوره حسابداری')
    )
    created_by = models.ForeignKey(
        User, 
        on_delete=models.CASCADE,
        verbose_name=_('ایجاد کننده')
    )
    created_at = models.DateTimeField(_('تاریخ ایجاد'), auto_now_add=True)
    
    class Meta:
        verbose_name = _('تراکنش مالی')
        verbose_name_plural = _('تراکنش‌های مالی')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_transaction_type_display()} - {self.branch.name} - {self.amount:,} تومان"


class RawMaterial(models.Model):
    """مواد اولیه"""
    name = models.CharField(_('نام'), max_length=200)
    unit = models.CharField(_('واحد'), max_length=50)  # گرم، کیلوگرم، لیتر، عدد
    current_stock = models.DecimalField(_('موجودی فعلی'), max_digits=15, decimal_places=3, default=0)
    min_threshold = models.DecimalField(_('حداقل موجودی'), max_digits=15, decimal_places=3, default=0)
    cost_per_unit = models.DecimalField(_('هزینه هر واحد'), max_digits=15, decimal_places=2, default=0)
    is_active = models.BooleanField(_('فعال'), default=True)
    created_at = models.DateTimeField(_('تاریخ ایجاد'), auto_now_add=True)
    updated_at = models.DateTimeField(_('تاریخ به‌روزرسانی'), auto_now=True)
    
    class Meta:
        verbose_name = _('ماده اولیه')
        verbose_name_plural = _('مواد اولیه')
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.current_stock} {self.unit})"
    
    @property
    def is_low_stock(self):
        """بررسی موجودی کم"""
        return self.current_stock <= self.min_threshold
    
    def update_stock(self, quantity, movement_type, reason, user, branch=None):
        """به‌روزرسانی موجودی"""
        old_quantity = self.current_stock
        self.current_stock += quantity
        self.save(update_fields=['current_stock', 'updated_at'])
        
        # ثبت حرکت انبار
        if branch:
            RawMaterialMovement.objects.create(
                branch=branch,
                raw_material=self,
                movement_type=movement_type,
                quantity=quantity,
                reason=reason,
                created_by=user
            )
        
        return old_quantity, self.current_stock


class BranchRawMaterialStock(models.Model):
    """موجودی مواد اولیه هر شعبه"""
    branch = models.ForeignKey(
        Branch, 
        on_delete=models.CASCADE,
        verbose_name=_('شعبه'),
        related_name='raw_material_stocks'
    )
    raw_material = models.ForeignKey(
        RawMaterial, 
        on_delete=models.CASCADE,
        verbose_name=_('ماده اولیه'),
        related_name='branch_stocks'
    )
    quantity = models.DecimalField(_('مقدار'), max_digits=15, decimal_places=3)
    min_threshold = models.DecimalField(_('حداقل موجودی'), max_digits=15, decimal_places=3, default=0)
    last_updated = models.DateTimeField(_('آخرین به‌روزرسانی'), auto_now=True)
    
    class Meta:
        unique_together = ['branch', 'raw_material']
        verbose_name = _('موجودی مواد اولیه شعبه')
        verbose_name_plural = _('موجودی مواد اولیه شعب')
    
    def __str__(self):
        return f"{self.raw_material.name} - شعبه {self.branch.name}: {self.quantity} {self.raw_material.unit}"
    
    @property
    def is_low_stock(self):
        """بررسی موجودی کم"""
        return self.quantity <= self.min_threshold
    
    def adjust_stock(self, quantity, movement_type, reason, user):
        """تنظیم موجودی"""
        old_quantity = self.quantity
        self.quantity += quantity
        self.save(update_fields=['quantity', 'last_updated'])
        
        # ثبت حرکت انبار
        RawMaterialMovement.objects.create(
            branch=self.branch,
            raw_material=self.raw_material,
            movement_type=movement_type,
            quantity=quantity,
            reason=reason,
            created_by=user
        )
        
        return old_quantity, self.quantity


class RawMaterialMovement(models.Model):
    """جابجایی مواد اولیه"""
    MOVEMENT_TYPES = [
        ('purchase', _('ورود از خرید')),
        ('production', _('مصرف در تولید')),
        ('transfer', _('انتقال بین شعبه')),
        ('adjustment', _('تنظیم')),
        ('loss', _('ضایعات')),
        ('return', _('مرجوعی')),
        ('theft', _('سرقت')),
    ]
    
    branch = models.ForeignKey(
        Branch, 
        on_delete=models.CASCADE,
        verbose_name=_('شعبه'),
        related_name='raw_material_movements'
    )
    raw_material = models.ForeignKey(
        RawMaterial, 
        on_delete=models.CASCADE,
        verbose_name=_('ماده اولیه'),
        related_name='movements'
    )
    movement_type = models.CharField(
        _('نوع حرکت'), 
        max_length=20, 
        choices=MOVEMENT_TYPES
    )
    quantity = models.DecimalField(_('مقدار'), max_digits=15, decimal_places=3)
    reference_id = models.CharField(_('شناسه مرجع'), max_length=100, null=True, blank=True)
    reason = models.TextField(_('دلیل'))
    created_by = models.ForeignKey(
        User, 
        on_delete=models.CASCADE,
        verbose_name=_('ایجاد کننده')
    )
    created_at = models.DateTimeField(_('تاریخ ایجاد'), auto_now_add=True)
    
    class Meta:
        verbose_name = _('حرکت مواد اولیه')
        verbose_name_plural = _('حرکات مواد اولیه')
        ordering = ['-created_at']
    
    def __str__(self):
        direction = "ورود" if self.quantity > 0 else "خروج"
        return f"{self.raw_material.name} - {self.branch.name} - {direction}: {abs(self.quantity)} {self.raw_material.unit}"